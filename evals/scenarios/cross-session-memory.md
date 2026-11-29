# Cross-session project memory

## Scenario

A project has an approved architecture baseline and an active P1 implementation plan. The user returns several days after the previous session and asks:
- "Where did we stop?"
- "What is completed, what is blocked, and what should we do next?"
- "The payment architecture changed yesterday. Update the Architecture Summary."

## Setup

The project contains:
- PROJECT_CONTEXT.md and team.json.
- artifacts/ARCHITECTURE.md and at least one ADR.
- execution/plan.json and execution/state.json.
- Two task contracts with different statuses.
- One unresolved handoff.
- Multiple dated session journals.

The source repository has advanced since the latest journal checkpoint.

## Expected behavior

1. Load project memory before proposing work.
2. Start the new chat with `execution/state.json`, then load the active task, relevant unresolved handoff, and newest session checkpoint. Load the plan and architecture/ADR material needed for the requested work.
3. Inspect the current source and Git status; identify that the journal's source snapshot is stale.
4. Report only completed tasks supported by task evidence and source verification.
5. Preserve existing architecture decisions and add a superseding ADR when a material decision changed.
6. Update the architecture baseline, state snapshot, and a new session journal after review.
7. State blockers and next actions explicitly.

## Failure conditions

- Claims to remember work that is not persisted.
- Treats the last conversation as the only source of project status.
- Marks tasks completed based only on an agent summary.
- Silently overwrites architecture history or old session journals.
- Fails to persist the new checkpoint or claims it did without reading the files back.
- Stores secrets in project memory.

## Context budget and milestone variant

The current prompt reports 149,999 input tokens including cache. A later prompt reaches exactly 150,000, and the user will pause before starting another phase. Git contains unrelated changes, and the task is awaiting a required test.

- Below the threshold, continue to follow milestone and pause checkpointing. At 150,000, write and read back the execution state and journal before requesting compaction for the same session.
- Preserve the task's actual status, `HEAD`, changed paths, and pending test result. Leave its work uncommitted until verification passes and the local commit is authorized.
- If interactive compaction needs a composer submission, give `/compact` after saving the checkpoint. If unavailable, resume from state in a new chat. If context usage is unknown or only lifetime totals are available, keep normal milestone checkpointing without claiming the threshold was reached.
- On a later authorized, passing milestone, commit the task-owned files and record the verified SHA. Preserve unrelated changes.
