# Project Execution Artifacts

The Team Orchestrator stores plans, current execution state, task contracts, handoffs, and session checkpoints under .agent-ecosystem/execution/.

## Persistence layers

- Project memory: PROJECT_CONTEXT.md, architecture documents, and ADRs describe durable project knowledge and approved decisions.
- `state.json` summarizes active work. `plan.json` describes phases and approval gates. `tasks/` keeps the detailed contracts for all tasks, including completed and failed work.
- Session journal: sessions/ contains append-only records of work performed, decisions, blockers, verification, and next actions.

## Startup / resume

Before continuing existing work, read PROJECT_CONTEXT.md, team.json, state.json, plan.json, relevant architecture/ADRs, active task contracts, unresolved handoffs, and the latest session checkpoint. Reconcile the checkpoint against current source code and source-control status.

## Checkpoint

Use `session-checkpoint` after a task completes, fails, or becomes blocked and before returning control. Publish the snapshot with the skill's state writer, create a new dated journal, and read back both records.

The Team Orchestrator provides the revision it read to the state writer. If another chat updated state in the meantime, reconcile and retry from the latest revision. Keep the `.state.lock` file local. Specialists provide handoffs to the orchestrator.

## Evidence and privacy

A completed task requires acceptance criteria and verification evidence. Agent self-report alone is insufficient. Never store credentials, tokens, private keys, passwords, or sensitive personal data here.

Git provides history and recovery when these files are committed. Do not commit or push project memory unless the user or project policy authorizes it.
