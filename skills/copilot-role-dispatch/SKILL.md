---
name: copilot-role-dispatch
description: >-
  In GitHub Copilot, coordinate specialist work or delegate a bounded architecture,
  product design, frontend, backend, infrastructure, or QA task using the host's native subagent.
---

# Copilot Role Dispatch

Use this workflow in Copilot when the user asks for specialist work or an approved task warrants a specialist. In Copilot CLI, use the built-in `general-purpose` subagent through `task`. It receives repository instructions and the tool permissions of the current Copilot session.

1. Read the relevant role in [the role prompts](references/roles.md) and the project's current task, rules, and constraints. When resuming, use `project-memory` to load only the relevant persisted state.
2. Establish which read, write, terminal, or other capabilities the task needs. Verify native delegation in this session and keep existing approval boundaries and permission denials in effect.
3. Give one worker a fresh, bounded prompt using the template below. In Copilot CLI set `agent_type` to `general-purpose`. A role label belongs in the prompt. On another Copilot surface, use its equivalent general-purpose native subagent when available.
4. Check the worker's changed paths, actual verification evidence, and unresolved blockers. The coordinator updates shared execution state and verifies acceptance criteria. If native delegation is unavailable, execute the bounded task directly when authorized and capable, or report the precise blocker.

## Delegation prompt template

```text
Role: <copy the relevant role instructions from references/roles.md>
Objective and evidence of completion: <task, expected outcome, acceptance checks>
Workspace and scope: <working directory, owned paths, constraints, out-of-scope work>
Context to load: <relevant task contract, project rule paths, skills and source files>
Allowed operations: <operations needed for this task within Copilot's host permissions>
Handoff: <changed files, tests actually run and results, blockers, next action>
```

Share task-specific context and rule references. Use independent workers for implementation and QA when required by the project. For read-only roles, omit edits and commands from the assignment and use the host permission controls when an operation must be prevented.
