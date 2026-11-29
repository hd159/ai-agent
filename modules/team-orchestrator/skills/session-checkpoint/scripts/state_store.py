#!/usr/bin/env python3
"""Read and update the project execution snapshot with a revision check."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import errno
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile


SCHEMA_VERSION = "1.1.0"
TERMINAL_STATUSES = {"completed", "failed"}
ACTIVE_STATUSES = {"pending", "blocked", "ready_for_dispatch", "dispatched", "in_progress", "in_review"}
PROJECT_STATUSES = {"planning", "awaiting_approval", "ready_for_dispatch", "in_progress",
                    "blocked", "in_review", "completed"}
TEXT_FIELDS = {"current_phase", "current_focus", "last_session_id", "source_commit"}
LIST_FIELDS = {"blockers", "pending_decisions", "next_actions"}


class StateConflict(Exception):
    """The update needs to be reconciled against a fresh snapshot."""


@contextmanager
def state_lock(execution: Path):
    # Keep a stable lock file. Replacing or unlinking it could split the lock.
    with (execution / ".state.lock").open("a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt

                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise
            raise StateConflict("Another process holds the state lock. Read state again before retrying.") from error
        yield


def read_object(path: Path) -> tuple[dict, bytes]:
    content = path.read_bytes()
    try:
        value = json.loads(content)
    except ValueError as error:
        raise ValueError(f"Invalid JSON in {path}: {error}") from error
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value, content


def read_state(path: Path) -> tuple[dict, str]:
    state, content = read_object(path)
    if not isinstance(state.get("tasks"), list) or not all(isinstance(task, dict) for task in state["tasks"]):
        raise ValueError(f"Expected a list of task summaries in {path}")
    state["tasks"] = [task for task in state["tasks"] if task.get("status") not in TERMINAL_STATUSES]
    return state, sha256(content).hexdigest()


def read_patch(path: Path) -> dict:
    patch, _ = read_object(path)
    for key, value in patch.items():
        if key == "status" and isinstance(value, str) and value in PROJECT_STATUSES:
            continue
        if key in TEXT_FIELDS and (value is None or isinstance(value, str)):
            continue
        if key in LIST_FIELDS and isinstance(value, list) and all(isinstance(item, str) for item in value):
            continue
        raise ValueError(f"Unsupported field or value {key!r} in {path}")
    return patch


def active_tasks(directory: Path, previous: list[dict]) -> list[dict]:
    if not directory.is_dir():
        raise FileNotFoundError(f"Missing task contract directory: {directory}")
    summaries = {task.get("task_id"): task for task in previous}
    active = []
    for path in sorted(directory.glob("*.json")):
        task, _ = read_object(path)
        task_id, status, owner = task.get("task_id"), task.get("status"), task.get("owner")
        if task_id != path.stem or not isinstance(owner, str) or not isinstance(status, str):
            raise ValueError(f"Invalid task ID, status, or owner in {path}")
        if status in TERMINAL_STATUSES:
            continue
        if status not in ACTIVE_STATUSES:
            raise ValueError(f"Invalid task status {status!r} in {path}")
        summary = {"task_id": task_id, "status": status, "owner": owner}
        for field in ("evidence", "blockers"):
            if field in summaries.get(task_id, {}):
                summary[field] = summaries[task_id][field]
        active.append(summary)
    return active


def update_state(path: Path, expected_revision: str, patch: dict) -> tuple[dict, str]:
    with state_lock(path.parent):
        state, revision = read_state(path)
        if revision != expected_revision:
            raise StateConflict("State revision changed. Read state again and reconcile your changes before retrying.")

        state.update(patch)
        now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        if patch.get("last_session_id") is not None:
            state["last_checkpoint_at"] = now
        state.update(schema_version=SCHEMA_VERSION, updated_at=now,
                     tasks=active_tasks(path.parent / "tasks", state["tasks"]))
        content = (json.dumps(state, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        with NamedTemporaryFile(dir=path.parent, prefix=".state-", suffix=".tmp", delete=False) as output:
            temporary = Path(output.name)
        try:
            temporary.write_bytes(content)
            os.chmod(temporary, path.stat().st_mode)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        return state, sha256(content).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("read", "update"))
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--expected-revision", help="Revision printed by read before preparing the update")
    parser.add_argument("--patch", type=Path, help="Optional JSON object with project summary fields to update")
    args = parser.parse_args()
    if args.mode == "read" and (args.expected_revision is not None or args.patch is not None):
        parser.error("--expected-revision and --patch apply only to update")
    if args.mode == "update" and not re.fullmatch(r"[0-9a-f]{64}", args.expected_revision or ""):
        parser.error("update requires --expected-revision from read")

    path = args.project.resolve() / ".agent-ecosystem/execution/state.json"
    try:
        if args.mode == "read":
            state, revision = read_state(path)
        else:
            patch = read_patch(args.patch) if args.patch is not None else {}
            state, revision = update_state(path, args.expected_revision, patch)
    except StateConflict as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 3
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(json.dumps({"revision": revision, "state": state}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
