# Native Runtime Adapters

Project adapters put the ecosystem's native configuration in an application repository. For plugin installation, see the [installation quickstart](../../README.md#installation).

| Adapter | Native instructions | Native specialist agents | Native skills |
|---|---|---|---|
| [Antigravity](antigravity/README.md) | Plugin rules | Plugin agents | Plugin skills |
| [`codex`](codex/README.md) | `AGENTS.md` | `.codex/agents/*.toml` | `.agents/skills/` |
| [`copilot`](copilot/README.md) | `.github/copilot-instructions.md` | Built-in subagents with role prompts | `.github/skills/` |
| [`claude-code`](claude-code/README.md) | `CLAUDE.md` | `.claude/agents/*.md` | `.claude/skills/` |
| [`cursor`](cursor/README.md) | `.cursor/rules/ai-agent-ecosystem.mdc` | `.cursor/agents/*.md` | `.cursor/skills/` |

## Install a project adapter

Run these commands in Bash with Git and [uv](https://docs.astral.sh/uv/getting-started/installation/) installed. Replace `../my-project` with the target repository path and `codex` with the adapter you want. Use `all` for all four project adapters.

```bash
git clone https://github.com/hd159/ai-agent.git
cd ai-agent
uv run --python 3.12 python scripts/install_adapter.py --adapter codex --target "../my-project" --dry-run
```

Review the preview, then install. Open a fresh coding-agent session in the target repository.

```bash
uv run --python 3.12 python scripts/install_adapter.py --adapter codex --target "../my-project"
```

The installer preserves user-authored instructions, reports conflicting files it leaves untouched, and records its files in `.agent-ecosystem/adapters/` in the target repository. For a branch or tag, pass `--branch <ref>` to `git clone`.

## Update or uninstall a project adapter

To update, run `git pull --ff-only` in the ecosystem clone, then repeat the preview and install for the same target and adapter.

Add `--uninstall` to remove adapter-managed files and instruction blocks.

```bash
uv run --python 3.12 python scripts/install_adapter.py --adapter codex --target "../my-project" --uninstall
```

See the [adapter architecture](../architecture/MULTI-PLATFORM-ADAPTERS.md) for generation and ownership details, and the [marketplace guide](../marketplaces/README.md) for plugin packaging.
