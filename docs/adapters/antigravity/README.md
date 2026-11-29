# Antigravity Adapter — v0.3.2 (backward-compatible)

## Install from GitHub

```bash
agy plugin install https://github.com/hd159/ai-agent
```

After installing, use these commands to check that Antigravity discovers the plugin and agents.

```bash
agy plugin list
agy agents
```

In the app, select **Team Orchestrator** from the agent picker or open **Customizations → Installed → AI Agent Ecosystem → Agents**. The app's `@` picker searches project references. In the CLI, run `agy --agent team-orchestrator` from your project root. [Antigravity plugins](https://antigravity.google/docs/plugins)

## Team preset

The plugin includes all seven roles. The [project bootstrap guide](../../PROJECT-BOOTSTRAP.md) explains how to initialize the SaaS MVP team and its project memory.

## Runtime contract

All seven Antigravity profiles declare 13 built-in tools and inherit the session's MCP servers and customizations. [Agent tool policy](../../../contracts/agent-tool-policy.json)

Run `capability-smoke-test` in the active agent, session, and workspace to verify the operations you need. [Agent diagnostics](../../AGENT-DIAGNOSTICS.md)

## Update and uninstall

Run the same GitHub install command again to update. Open a fresh session to load the new profiles.

The plugin is registered as `ai-agent` for uninstall.

```bash
agy plugin uninstall ai-agent
```
