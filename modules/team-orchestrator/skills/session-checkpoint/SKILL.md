---
name: session-checkpoint
disable-model-invocation: true
description: >-
  Persist work completed, task progress, blockers, decisions, verification
  evidence, and next actions to project execution state and an append-only
  session journal at task milestones, before pausing, and before context
  compaction at 150,000 tokens.
---

# Session Checkpoint

Use this procedure after a meaningful task outcome, when work becomes blocked, before switching major workstreams, before a pause or handoff, and before compacting a chat that reached the context budget.

## 1. Gather facts

Inspect the current task contract, relevant changed files, source-control diff/status, verification output, and specialist handoffs. Separate verified facts from agent-reported claims and assumptions.

From the target project root, read the state and save its `revision` before preparing the checkpoint. Replace `<skill-dir>` with the directory containing this `SKILL.md`.

```bash
python "<skill-dir>/scripts/state_store.py" read --project .
```

If the milestone is coherent, verified, and local commits are authorized, review the staged diff and commit only task-owned changes. Record the resulting SHA. For uncommitted work, record `HEAD`, the working-tree status, the changed paths, and which checks passed or still need to run. Reconfirm any verification evidence that the project gate requires to match the committed revision.

## 2. Update task records

For every affected task:
- Set the accurate status: pending, blocked, ready_for_dispatch, dispatched, in_progress, in_review, completed, or failed.
- Record the owner, changed artifacts, verification results, evidence references, blockers, and next action.
- Mark completed only when acceptance criteria and required verification evidence are satisfied.
- Do not erase earlier evidence; append or reference the new result.

## 3. Reconcile execution state

The Team Orchestrator publishes the snapshot with the bundled writer. Specialists return handoffs. Prepare a JSON file with the next journal's `last_session_id` and any project fields you intend to change. Other supported fields are `status`, `current_phase`, `current_focus`, `source_commit`, `blockers`, `pending_decisions`, and `next_actions`.

```bash
python "<skill-dir>/scripts/state_store.py" update --project . --expected-revision "<revision>" --patch "<summary.json>"
```

The writer timestamps the update and rebuilds `tasks` from the task contracts. A patch with `last_session_id` also records the checkpoint time. `completed` and `failed` tasks remain in their individual files. Omit `--patch` to refresh the task list or migrate an older state while keeping the previous checkpoint. Use the writer for every snapshot change.

Exit code `3` means the lock is held or the state revision changed. Read the latest state and affected task contracts, reconcile your planned changes with the newer checkpoint, then retry. Keep `.state.lock` in place so concurrent writers use the same lock.

## 4. Write the session journal

Create a new file under execution/sessions/ named YYYY-MM-DD-<short-slug>.md. Never overwrite an earlier journal. Use the project timezone when known; otherwise record the actual timezone offset used.

Include:
- Session ID, start/end timestamps, goal, and outcome.
- Work completed and task IDs.
- Work still in progress.
- Decisions made and ADR references.
- Blockers and unresolved questions.
- Changed files and artifacts.
- Tests/checks run and their actual results.
- Next actions in priority order.
- Source commit and whether the working tree was clean, when available.

## 5. Verify persistence

Use `state_store.py read` and read back the newly written journal. At the revision returned by `update`, confirm the active task statuses, blockers, and next actions agree. If the snapshot advanced again, reconcile against the newer state. Report any write or read-back failure and which records it affected.

## 6. Apply the context budget

Use **150,000 tokens** as the inclusive checkpoint-and-compact threshold. Check the current session at milestones and before another substantial phase. Prefer the host's active context count. For the latest prompt, count input including cache-read and cache-write once. Lifetime totals, output tokens, and another session's usage cannot establish this threshold.

When the current Antigravity session provides its transcript path or CLI status-line JSON, the bundled helper outputs the prompt count and action without copying transcript content into chat. The available modes are `context_budget.py --transcript <current-transcript-path>` and `context_budget.py --statusline` with that session's JSON on stdin. An `unknown` result still permits the normal milestone and pause checkpoints.

Once the checkpoint is written and read back, use the current session's native compact entry point if verified. For Antigravity App and interactive CLI, `/compact` is a command for the chat composer. If the runtime cannot submit it, give the user the checkpoint path and `/compact` as the next command. On hosts without compaction, or if compaction fails or leaves the session over budget, open a fresh chat from the checkpoint and follow `project-memory`. Use the latest measurement after compaction and avoid retrying on the same snapshot.

## Gate reconciliation

Before writing a checkpoint that claims `completed`, confirm the task's independent QA report and successful quality gate execution. Record gate command, exit status, verified source commit, and evidence paths in the session journal. A failed or unavailable gate must be recorded as a blocker; do not silently preserve a false `completed` status. After checkpointing, run `quality_gate.py validate` to detect task/state drift.
