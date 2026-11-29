# Codex Adapter — v0.4.0

## Install or update the plugin

Follow the [Codex quickstart](../../../README.md#codex) to install the shared skills in Codex Desktop or CLI. To follow a branch or tag, add `--ref <ref>` to the marketplace add command. To update an installed plugin, refresh its Git marketplace and run the install command again.

```bash
codex plugin marketplace upgrade ai-agent-ecosystem
codex plugin add ai-agent-ecosystem@ai-agent-ecosystem
```

Check the plugin in **Plugins** or `/plugins` after updating. [Codex marketplace CLI reference](https://learn.chatgpt.com/docs/developer-commands#codex-plugin-marketplace)

If marketplace listing reports `expected value at line 1 column 1` for your personal `~/.agents/plugins/marketplace.json`, check that the file contains valid JSON saved as UTF-8 without a byte order mark.

## Install into a project

Use `--adapter codex` in the [project adapter installer](../README.md#install-a-project-adapter) for the seven custom agents, project instructions, and shared skills. This setup also works with the Codex IDE extension. To update an existing project setup, pull the ecosystem source and [rerun the adapter](../README.md#update-or-uninstall-a-project-adapter).

## Generated layout

~~~text
AGENTS.md
.codex/
  agents/
    architecture-agent.toml
    backend-agent.toml
    frontend-agent.toml
    infrastructure-agent.toml
    qa-agent.toml
    team-orchestrator.toml
    uiux-design-agent.toml
.agents/
  skills/
    <skill-name>/
      SKILL.md
~~~

The installer merges a managed block into `AGENTS.md` and records its files in `.agent-ecosystem/adapters/codex.json`. Codex controls tool access and approvals for each session.

## Runtime verification

For a plugin install, open a new session and ask Codex to load `verification-before-completion`. For a project install, also confirm that `AGENTS.md` is loaded and ask Codex to delegate a read-only check to `qa-agent`. Use `capability-smoke-test` for the operations you need in that session.

To continue work on an initialized project, ask Codex to use `team-orchestrator` to resume from `.agent-ecosystem/execution/state.json` and the latest relevant checkpoint.

## Native references

- [Codex customization overview](https://learn.chatgpt.com/docs/customization/overview)
- [Codex custom subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [Codex skills](https://learn.chatgpt.com/docs/build-skills)
- [Codex AGENTS.md prompting guidance](https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide)
