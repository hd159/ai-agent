# GitHub Copilot instructions

This repository builds the AI Agent Ecosystem plugin and its runtime adapters. Follow the [shared constitution](../rules/AGENTS.md) and the [contribution guide](../CONTRIBUTING.md).

- Edit agent and skill sources under `modules/`. Regenerate the root bundle and `.github/agents/*.agent.md` with `uv run --no-project python scripts/build_single_plugin.py`.
- Use the reusable procedures in `skills/<skill-name>/SKILL.md`. Start with `capability-smoke-test` when work depends on runtime capabilities such as delegation or MCP.
- Keep Copilot profiles in `.github/agents/` compatible with repository custom agents. Delegate only when the active Copilot surface supports it, and verify the result before reporting completion.
- Run `scripts/build_single_plugin.py --check`, `scripts/validate_marketplaces.py`, and `scripts/validate_adapters.py` after changing generated profiles or plugin metadata. Run the unit tests for changes to build or installation behavior.
