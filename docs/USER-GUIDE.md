# AI Agent Ecosystem — User Guide

This guide covers using the agent team in Antigravity, Codex, GitHub Copilot, Claude Code, and Cursor, from opening a project to delegating work and resuming across sessions.

## 1. What is installed?

The ecosystem includes seven roles.

- Team Orchestrator — primary project coordinator.
- Architecture Agent — architecture, ADRs, module boundaries, task decomposition.
- UI/UX Design Agent — journeys, information architecture, interaction specifications.
- Frontend Agent — frontend implementation and tests.
- Backend Agent — APIs, domain logic, persistence, authorization, integrations.
- Infrastructure Agent — runtime, CI/CD, secrets, observability, operations.
- QA Agent — independent test planning, regression, acceptance evidence.

It also includes shared skills, engineering rules, team presets, and project templates. Keep product code, project context, decisions, and execution state in the application repository.

## 2. Install and verify

Choose your coding agent in the [installation quickstart](../README.md#installation). Start a fresh session after installing or updating, then ask the agent to load `verification-before-completion` to check skill discovery. Each quickstart links to its runtime's update and verification steps.

## 3. Set up a project adapter

Use a project adapter when the team needs repository-local rules and skills, or to install all seven named Codex subagents. [Project adapter installation](adapters/README.md#install-a-project-adapter)

## 4. Open the correct workspace

Open the root directory of the application you want the agents to work on, for example:

~~~text
C:\work\certvault
~~~

The active workspace should be the product repository, not the ai-agent plugin source repository. In a multi-root workspace, confirm which root contains the files the task should change.

## 5. New project vs existing project

First check whether the project already has a non-empty .agent-ecosystem directory.

- If it exists and contains project memory, do not initialize it again. Ask Team Orchestrator to resume and reconcile it.
- If it does not exist, initialize it once using Project Bootstrap.
- If it exists but is empty, the bootstrap script can populate it.
- If it contains partial files, preserve them and ask Orchestrator to reconcile; do not delete the directory to force initialization.

A new project usually starts with discovery, MVP scope, architecture, and approval. An existing project starts with source inspection, architecture recovery, audit reconciliation, and current-state reporting.

## 6. Start work with Team Orchestrator

In Antigravity, select Team Orchestrator in the app or run `agy --agent team-orchestrator` in the CLI. In Codex, Claude Code, or Cursor with the role available, ask for `team-orchestrator`. In Copilot, ask for the orchestration role using `copilot-role-dispatch`. [Antigravity agent selection](adapters/antigravity/README.md#install-from-github)

For a new project:

~~~text
Initialize this project. Inspect the repository, understand the product and
technology stack, and create the project context. Start with read-only
discovery. Report the current architecture, risks, unknowns, and recommended
next steps. Do not implement code until I approve the scope.
~~~

For an existing project:

~~~text
Resume this project. Read .agent-ecosystem project memory, inspect Git status
and the current source, reconcile the latest checkpoint, and report completed
work, in-progress tasks, blockers, pending decisions, and the next action.
Do not assume old task statuses are still accurate.
~~~

For a quick status:

~~~text
Show project status from state.json and verify it against the current Git
state. Summarize completed, active, blocked, and next tasks.
~~~

## 7. Which agent should I call?

Use Team Orchestrator for work that spans roles, has dependencies, needs a plan, or should be tracked across sessions.

Call a specialist directly for a focused, bounded task:

| Agent | Good direct assignment |
|---|---|
| Architecture Agent | Review a module boundary, API contract, data model, or ADR |
| UI/UX Design Agent | Design a user journey or page specification |
| Frontend Agent | Implement a defined component or frontend bug fix |
| Backend Agent | Implement a defined endpoint, domain rule, or migration |
| Infrastructure Agent | Review CI/CD, Docker, cloud configuration, or observability |
| QA Agent | Build a test matrix or independently verify a completed change |

A specialist assignment should include the goal, relevant files, constraints, acceptance criteria, and whether implementation is authorized.

## 8. Common work modes

### New feature

Ask Orchestrator to clarify the user outcome, inspect the current architecture, request UX/architecture input as needed, define contracts, create task contracts, dispatch ready work, and coordinate QA.

Approve material changes to product scope, API/data contracts, architecture, and deployment before implementation crosses those gates.

### Bug fix

Ask Orchestrator to reproduce the issue, identify root cause, add a regression test, assign the smallest suitable owner, implement the fix, and request independent verification. Avoid unrelated refactoring.

### Refactoring

Define the behavior that must remain unchanged. Require baseline tests, a bounded file scope, migration/compatibility notes, and regression evidence. Split large refactors into safe increments.

### Architecture or security review

Ask Architecture Agent to inspect actual source and compare it with existing architecture documents and ADRs. Findings must include evidence, severity, confidence, affected paths, recommended remediation, and verification steps.

### Release or deployment

Ask QA and Infrastructure to verify release readiness, rollback, migrations, monitoring, secrets, and operational risks. Production-impacting actions require explicit user approval.

## 9. How task delegation works

Orchestrator creates a task contract before dispatch. A task should include:

- Task ID, title, and one accountable owner.
- Objective, inputs, scope, and exclusions.
- Dependencies and owned paths.
- Acceptance criteria and verification commands.
- Current status, blockers, and evidence.

The normal task lifecycle is:

~~~text
pending -> ready_for_dispatch -> dispatched -> in_progress
        -> in_review -> completed
                    -> blocked / failed
~~~

Only report a task as dispatched after a real subagent invocation. Only report it as completed after acceptance criteria and verification evidence are satisfied.

The default SaaS MVP team allows at most three parallel specialists. Do not allow parallel agents to edit overlapping paths. Use isolated branch/worktree execution for parallel code changes when supported by the host; otherwise serialize conflicting work.

## 10. Persistent project memory

Project memory lives in the application's repository:

~~~text
.agent-ecosystem/
├── PROJECT_CONTEXT.md
├── team.json
├── artifacts/
│   ├── architecture/
│   ├── adr/
│   └── product/
└── execution/
    ├── plan.json
    ├── state.json
    ├── tasks/
    ├── handoffs/
    ├── sessions/
    └── decisions/
~~~

- PROJECT_CONTEXT.md: stable product context and constraints.
- team.json: selected team and workflow policy.
- artifacts/: architecture, ADR, product, and delivery documents.
- plan.json: phases and approval gates.
- `state.json` summarizes active tasks and next actions. Completed and failed task records stay in `tasks/`.
- tasks/: detailed task contracts.
- handoffs/: specialist results and evidence.
- sessions/: append-only session checkpoints.
- decisions/: decision log and references.

At meaningful task boundaries and before handing control back, Orchestrator updates the task contract and uses `session-checkpoint` to publish the active snapshot with a revision check and record a dated journal. Keep credentials, tokens, and private keys out of project memory.

## 11. Agent tools and permissions

Every Antigravity plugin agent explicitly declares the **exact 13 built-in tools** and sets `commandExecutionPolicy: auto`. Keep these fields on all seven agents:

~~~yaml
mainAgent: true
subagent: true
commandExecutionPolicy: auto
tools:
  - read_file
  - write_file
  - edit_file
  - run_command
  - define_subagent
  - invoke_subagent
  - manage_subagents
  - manage_task
  - schedule
  - search_web
  - send_message
  - generate_image
  - ask_question
inheritMcp: true
inheritCustomizations: true
~~~

Do not remove the `tools` list or change the execution policy to an implicit default. Live Antigravity runtime testing confirmed that omitting `tools` while `subagent: true` is present exposes only a six-tool read-only baseline. Explicitly declaring the 13 tools and `commandExecutionPolicy: auto` unlocks the tested full execution and native delegation behavior.

This policy applies to Antigravity. Codex and Claude Code use native profiles. Copilot uses role prompts for its built-in subagents and follows the active Copilot tool policy.

The agent role defines responsibility and task ownership, **not which tools the host exposes**. The manifest describes tool exposure; it does not authorize an operation or guarantee that it succeeds.

### User-controlled permissions

Tool exposure is separate from authorization. Antigravity's host settings remain authoritative for:
- Allow / Ask / Deny decisions and approval prompts.
- Terminal command auto-execution and sandbox mode.
- Workspace and non-workspace file access.
- MCP tool permissions and connected server availability.

On Windows, configure the relevant controls in Antigravity's Agent Settings / permission settings. The exact controls shown depend on the Antigravity version and account type. The plugin does not force Turbo, unrestricted filesystem access, or automatic command approval.

If an agent cannot perform an operation:
1. Confirm the latest plugin version is installed and the updated agent was discovered.
2. Check that its frontmatter declares the exact 13-tool list, `commandExecutionPolicy: auto`, and both inheritance fields.
3. Confirm the correct product repository is the active workspace.
4. Inspect the exact Antigravity permission prompt or denial.
5. Fix the user-controlled host permission only if you want to authorize that operation; do not narrow the plugin's toolset to work around it.

Official references:
- [Build plugins — bundled agents, all tools, and MCP inheritance](https://antigravity.google/docs/build-plugins)
- [Custom subagents](https://antigravity.google/docs/subagents)
- [Agent settings](https://antigravity.google/docs/agent-settings)
- [Permissions](https://antigravity.google/docs/permissions)

## 12. End a session

Ask:

~~~text
Checkpoint this session. Reconcile completed, active, blocked, and pending
tasks against source changes and test output. Update task contracts and
state.json, write a new dated session journal, read the files back, and tell
me exactly what is persisted and where the next session should resume.
~~~

A session checkpoint is an explicit agent action. Do not assume the host automatically saves a complete project journal when a conversation ends.

## 13. Validate tasks and release readiness

When using project memory, install CLI dependencies in the `ai-agent` source clone with `python -m pip install -r requirements-dev.txt`. Then run `python scripts/quality_gate.py validate --project <project-root>`, `python scripts/quality_gate.py task --project <project-root> --task-id <TASK-ID>`, or `python scripts/quality_gate.py release --project <project-root>`.

Verification records are stored under the **product** `.agent-ecosystem/execution/verification/` directory. QA must be independent from implementation. The orchestrator cannot mark tasks completed without passing verification. Full details and caveats: [Quality Gates](QUALITY-GATES.md).

## 14. Agent discovery and runtime troubleshooting

See [Agent Diagnostics](AGENT-DIAGNOSTICS.md) when App `@` reports no matches or the selected agent says it cannot write files/run commands. These are separate issues. A successful plugin validation does not demonstrate actual runtime tool access.

## 15. Capability audit for all agents

From a local ai-agent clone run `python scripts/validate_capabilities.py` and `python scripts/validate_adapters.py` after installing `requirements-dev.txt`. Static checks validate the Antigravity 13-tool declaration and native profile layouts. Then invoke `/capability-smoke-test` separately in a fresh session for each Antigravity agent. For Codex, Copilot, and Claude Code, test the equivalent real operations in the exact runtime and surface. MCP tools exist only when connected and authorized by the user.
