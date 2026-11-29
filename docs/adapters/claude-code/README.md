# Claude Code Adapter — v0.4.0

## Install or update the plugin

Use the [one-command install](../../../README.md#claude-code) with Claude Code v2.1.292 or later. Older versions support the following commands inside a Claude Code session.

```text
/plugin marketplace add hd159/ai-agent
/plugin install ai-agent-ecosystem@ai-agent-ecosystem
```

Run these shell commands to fetch updates, then start a new session or use `/reload-plugins`.

```bash
claude plugin marketplace update ai-agent-ecosystem
claude plugin update ai-agent-ecosystem@ai-agent-ecosystem
```

See the [Claude Code plugin guide](https://code.claude.com/docs/en/plugins/install#add-a-marketplace-and-install-in-one-command) for installation options and Git refs.

## Install into a project

Use `--adapter claude-code` in the [project adapter installer](../README.md#install-a-project-adapter) to keep instructions, subagents, and skills in the target repository. The installer merges a managed block into `CLAUDE.md` and records its files in `.agent-ecosystem/adapters/claude-code.json`. [Update or uninstall](../README.md#update-or-uninstall-a-project-adapter)

## Generated layout

~~~text
CLAUDE.md
.claude/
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

## Runtime verification

Start a new session, run `/agents`, and check for the specialist agents. For a project install, also confirm that `CLAUDE.md` loads. Use `capability-smoke-test` to check the operations your task needs. Claude Code controls tools and approvals for the session.

## Native references

- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code memory and CLAUDE.md](https://code.claude.com/docs/en/memory)
- [Anthropic guidance: CLAUDE.md, skills, hooks, and subagents](https://claude.com/blog/steering-claude-code-skills-hooks-subagents-and-more)
