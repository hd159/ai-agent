# Cursor Adapter — v0.4.0

## Install or update the plugin

Use the [Cursor quickstart](../../../README.md#cursor) to import the marketplace in **Customize**. If the import option is unavailable in your setup, use the project adapter below. [Cursor repository imports](https://cursor.com/docs/skills#installing-skills-from-a-repository)

On Teams or Enterprise, a team admin can import `https://github.com/hd159/ai-agent` through **Dashboard → Plugins & MCPs → Team Marketplaces → Add Marketplace → Import from Repo**. To update the team catalog, use **Refresh** or enable **Auto Refresh** in Marketplace Settings. [Cursor Team Marketplace](https://cursor.com/docs/plugins#add-a-team-marketplace)

## Install into a project

Use `--adapter cursor` in the [project adapter installer](../README.md#install-a-project-adapter) to install Cursor rules, agents, and skills in the target repository. The installer owns `ai-agent-ecosystem.mdc` as one file so its required frontmatter stays at the top. Keep your own rules in separate `.mdc` files. [Update or uninstall](../README.md#update-or-uninstall-a-project-adapter)

## Generated layout

~~~text
.cursor/
  rules/
    ai-agent-ecosystem.mdc
  agents/
    architecture-agent.md
    backend-agent.md
    frontend-agent.md
    infrastructure-agent.md
    qa-agent.md
    team-orchestrator.md
    uiux-design-agent.md
  skills/
    <skill-name>/
      SKILL.md
~~~

The project rule uses native MDC frontmatter:

~~~yaml
---
description: Shared AI Agent Ecosystem instructions for this project
alwaysApply: true
---
~~~

Each custom subagent uses Markdown YAML frontmatter with `name` and `description`, followed by the canonical role instructions. The shared skills are installed into `.cursor/skills/`, Cursor's native project skill directory.

## Runtime behavior

Cursor supports subagents in the Editor, CLI, and Cloud Agents. The seven generated profiles are discovered from `.cursor/agents/` and can be invoked by name (for example, `/team-orchestrator`) or selected by the parent agent for delegation.

Subagents start with a clean context. The parent must include the relevant task background, constraints, owned paths, acceptance criteria, and decisions in the delegation prompt. Do not assume that the subagent has the parent's conversation history.

Cursor Agent Skills are available from `.cursor/skills/` and can be invoked by slash command or attached as context. The adapter keeps this directory separate from Codex, Copilot, and Claude installer-owned skill locations so all runtimes can coexist in one project.

## Runtime verification

Open the target project in Cursor and start a fresh Agent session. Confirm:
1. `ai-agent-ecosystem.mdc` appears as an always-applied project rule.
2. The seven custom agents are discoverable under `.cursor/agents/`.
3. Shared skills are discoverable under `.cursor/skills/`.
4. The `capability-smoke-test` skill verifies read, write, shell, MCP, and delegation separately.

Generated profiles do not grant tool access or bypass Cursor's permissions, sandboxing, approval prompts, or organization policies. Static validation is not proof of live runtime execution.

## Native references

- [Cursor project rules](https://cursor.com/docs/rules)
- [Cursor custom subagents](https://cursor.com/docs/subagents)
- [Cursor Agent Skills](https://cursor.com/help/customization/skills)
- [Cursor CLI](https://cursor.com/docs/cli)
