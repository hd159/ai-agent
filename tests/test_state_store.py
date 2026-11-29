"""Exercise the state writer through the checkpoint skill's bundled CLI."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "modules/team-orchestrator/skills/session-checkpoint/scripts/state_store.py"


class StateStoreTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name)
        self.execution = self.project / ".agent-ecosystem/execution"
        self.tasks = self.execution / "tasks"
        self.tasks.mkdir(parents=True)
        self.state_path = self.execution / "state.json"
        state = {
            "schema_version": "1.0.0", "project_id": "sample", "team_id": "team",
            "status": "in_progress", "current_focus": "original",
            "updated_at": "2026-11-08T10:00:00Z", "last_checkpoint_at": "2026-11-08T10:00:00Z",
            "tasks": [{"task_id": "BE-001", "status": "completed"},
                      {"task_id": "BE-002", "status": "blocked", "blockers": ["approval"]}],
        }
        self.save(self.state_path, state)
        self.save(self.tasks / "BE-001.json", {"task_id": "BE-001", "status": "completed", "owner": "backend"})
        self.save(self.tasks / "BE-002.json", {"task_id": "BE-002", "status": "blocked", "owner": "backend"})
        self.save(self.tasks / "BE-003.json", {"task_id": "BE-003", "status": "failed", "owner": "backend"})

    @staticmethod
    def save(path, data):
        path.write_text(json.dumps(data), encoding="utf-8")

    def command(self, mode, *args):
        return [sys.executable, str(STORE), mode, "--project", str(self.project), *args]

    def run_store(self, mode, *args):
        return subprocess.run(self.command(mode, *args), capture_output=True, text=True, timeout=15)

    def read(self):
        result = self.run_store("read")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def patch(self, name, data):
        path = self.project / name
        self.save(path, data)
        return str(path)

    def test_migrates_legacy_snapshot_and_preserves_task_contracts(self):
        contracts = {path: path.read_bytes() for path in self.tasks.glob("*.json")}
        revision = self.read()["revision"]
        result = self.run_store("update", "--expected-revision", revision)
        self.assertEqual(result.returncode, 0, result.stderr)
        state = self.read()["state"]
        self.assertEqual(state["schema_version"], "1.1.0")
        self.assertEqual(state["last_checkpoint_at"], "2026-11-08T10:00:00Z")
        self.assertEqual(state["tasks"], [
            {"task_id": "BE-002", "status": "blocked", "owner": "backend", "blockers": ["approval"]},
        ])
        self.assertEqual({path: path.read_bytes() for path in contracts}, contracts)

    def test_reopened_and_completed_tasks_follow_their_contracts(self):
        revision = self.read()["revision"]
        self.save(self.tasks / "BE-002.json", {"task_id": "BE-002", "status": "completed", "owner": "backend"})
        self.save(self.tasks / "BE-003.json", {"task_id": "BE-003", "status": "in_review", "owner": "backend"})
        patch = self.patch("checkpoint", {"last_session_id": "review"})
        result = self.run_store("update", "--expected-revision", revision, "--patch", patch)
        self.assertEqual(result.returncode, 0, result.stderr)
        state = self.read()["state"]
        self.assertEqual(state["last_session_id"], "review")
        self.assertEqual(state["last_checkpoint_at"], state["updated_at"])
        self.assertEqual(state["tasks"], [{"task_id": "BE-003", "status": "in_review", "owner": "backend"}])

    def test_two_chats_with_the_same_revision_cannot_both_publish(self):
        revision = self.read()["revision"]
        paths = [self.patch(name, {"current_focus": name}) for name in ("first", "second")]
        with subprocess.Popen(self.command("update", "--expected-revision", revision, "--patch", paths[0]),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as first:
            second = self.run_store("update", "--expected-revision", revision, "--patch", paths[1])
            first_output, first_error = first.communicate(timeout=15)
        self.assertEqual(sorted([first.returncode, second.returncode]), [0, 3], (first_error, second.stderr))
        winner = json.loads(first_output if first.returncode == 0 else second.stdout)
        self.assertEqual(self.read(), winner)

        stale = self.run_store("update", "--expected-revision", revision, "--patch", paths[0])
        self.assertEqual(stale.returncode, 3, stale.stderr)
        self.assertIn("revision", stale.stderr.lower())
        self.assertEqual(self.read(), winner)

    def test_lock_blocks_another_process_and_releases_when_holder_dies(self):
        revision = self.read()["revision"]
        hold_lock = (
            "import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); "
            "from state_store import state_lock\n"
            "with state_lock(Path(sys.argv[2])):\n"
            "    print('locked', flush=True)\n"
            "    sys.stdin.read()\n"
        )
        with subprocess.Popen([sys.executable, "-c", hold_lock, str(STORE.parent), str(self.execution)],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as holder:
            try:
                self.assertEqual(holder.stdout.readline().strip(), "locked")
                blocked = self.run_store("update", "--expected-revision", revision)
                self.assertEqual(blocked.returncode, 3, blocked.stderr)
                self.assertIn("lock", blocked.stderr.lower())
            finally:
                holder.kill()
                holder.wait(timeout=15)
        result = self.run_store("update", "--expected-revision", revision)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_patch_or_task_leaves_snapshot_unchanged(self):
        original = self.state_path.read_bytes()
        revision = self.read()["revision"]
        invalid_patch = self.patch("invalid", {"tasks": []})
        patch_result = self.run_store("update", "--expected-revision", revision, "--patch", invalid_patch)
        self.assertNotEqual(patch_result.returncode, 0)
        self.assertIn("tasks", patch_result.stderr)
        self.assertEqual(self.state_path.read_bytes(), original)

        self.save(self.tasks / "BE-002.json", {"task_id": "BE-002", "status": "invalid", "owner": "backend"})
        task_result = self.run_store("update", "--expected-revision", revision)
        self.assertNotEqual(task_result.returncode, 0)
        self.assertIn("BE-002.json", task_result.stderr)
        self.assertEqual(self.state_path.read_bytes(), original)
