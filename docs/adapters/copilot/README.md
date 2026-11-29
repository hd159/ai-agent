# GitHub Copilot Adapter — v0.4.0

The Copilot adapter installs repository instructions and skills for GitHub Copilot CLI and supported IDE agent modes. The role dispatch skill supplies seven specialist prompts for Copilot's native workers.

## Install the Copilot CLI plugin

```bash
copilot plugin marketplace add hd159/ai-agent
copilot plugin install ai-agent-ecosystem@ai-agent-ecosystem
copilot plugin list
```

Start a new Copilot CLI session and ask for a bounded specialist task, for example “Use `copilot-role-dispatch` to have QA verify these acceptance checks.” The session-start hook introduces the skill. It provides the role and task scope to Copilot's built-in `general-purpose` subagent, which uses the active host tool permissions and receives repository instructions. [GitHub Copilot CLI subagents](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#custom-agents)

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

Skills use `.github/skills`, Copilot's native project-level location. The project adapter includes the shared constitution and the role dispatch instruction in its managed block.

## Install into a project

From a clone of this ecosystem repository:

~~~powershell
python .\scripts\install_adapter.py --adapter copilot --target ..\my-project --dry-run
python .\scripts\install_adapter.py --adapter copilot --target ..\my-project
~~~

The installer merges ecosystem instructions into `.github/copilot-instructions.md` using managed markers. Updating a previous installation removes the generated profiles registered to this adapter. User-owned profiles and instructions are preserved. The registry lives at `.agent-ecosystem/adapters/copilot.json`.

Update by running the install command again. Uninstall only ecosystem-managed files and the managed instruction block with:

~~~powershell
python .\scripts\install_adapter.py --adapter copilot --target ..\my-project --uninstall
~~~

## Surface compatibility

Verify native delegation in the active Copilot surface. Where delegation is unavailable, the skill describes when the primary agent can perform the scoped work directly. Tool access and approvals follow the host policy.

## Runtime verification

Start a new Copilot CLI or supported IDE agent session. Confirm the dispatch skill loads and the native worker receives the repository instructions. Verify the actual operations required by the task and record their results.

## Native references

- [Copilot custom agents](https://docs.github.com/en/copilot/concepts/customizations/custom-agents)
- [Copilot customization feature matrix](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)
- [Copilot Agent Skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)
- [Copilot CLI custom agents](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/invoke-custom-agents)
