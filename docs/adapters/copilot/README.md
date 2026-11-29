# GitHub Copilot Adapter — v0.4.0

## Install or update the CLI plugin

Use `copilot plugin install hd159/ai-agent` for the default branch. To update a direct install, run `copilot plugin update ai-agent-ecosystem`. [Copilot CLI plugin commands](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference#plugin-specification-for-install-command)

### Install the preview branch

Register `codex/antigravity-context-checkpoint` as a marketplace source to test the role-dispatch build on that branch.

```bash
copilot plugin marketplace add 'hd159/ai-agent#codex/antigravity-context-checkpoint'
copilot plugin install ai-agent-ecosystem@ai-agent-ecosystem
```

For a marketplace install, run `copilot plugin marketplace update ai-agent-ecosystem` before updating the plugin. Use `copilot plugin list` to check the installation. [Copilot CLI marketplace commands](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference#copilot-plugin-marketplace-alias-marketplaces-subcommands)

## Install into a project

Use `--adapter copilot` in the [project adapter installer](../README.md#install-a-project-adapter) for repository rules and skills in Copilot CLI and supported IDE agent modes. The adapter merges a managed block into `.github/copilot-instructions.md` and records its files in `.agent-ecosystem/adapters/copilot.json`.

When updating an older adapter installation, rerun it to remove the old specialist profiles recorded in its registry. User-authored profiles are preserved. [Update or uninstall](../README.md#update-or-uninstall-a-project-adapter)

## Generated layout

~~~text
.github/
  copilot-instructions.md
  skills/
    copilot-role-dispatch/
      SKILL.md
      references/roles.md
    <skill-name>/
      SKILL.md
~~~

## Runtime verification

Open a new session and ask “Use `copilot-role-dispatch` to have QA review these acceptance criteria.” Confirm that the skill sends the role and scope to a built-in `general-purpose` subagent and that it receives the applicable repository instructions. Tool access and approvals follow the active Copilot surface and policy. Where delegation is unavailable, the skill describes when the primary agent can perform the scoped work directly.

## Native references

- [Copilot custom agents](https://docs.github.com/en/copilot/concepts/customizations/custom-agents)
- [Copilot customization feature matrix](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)
- [Copilot Agent Skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)
- [Copilot CLI custom agents](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/invoke-custom-agents)
