# Install Plotloom

## Requirements

- Python 3.10 or newer, with pip and virtual environment support.
- Git to fetch the source.
- An agent host for interactive writing and critique. The CLI alone runs workspace checks, scripted examples, and exports.

Install from the repository so the CLI and generated skills come from the same revision.

### macOS and Linux

```sh
git clone https://github.com/Rnov24/plotloom.git
cd plotloom
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
plotloom --help
```

### Windows PowerShell

```powershell
git clone https://github.com/Rnov24/plotloom.git
Set-Location plotloom
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\plotloom.exe --help
```

Use the full path to the virtual environment's `Scripts\plotloom.exe` if you run commands without activating that environment.

## Install skills into a fiction workspace

Run this inside your manuscript folder, or pass that folder as the first argument. Use a new folder for a trial.

```sh
plotloom install . --target all --title "My Novel"
plotloom lint .
```

| Target | Skill location |
| --- | --- |
| `claude` | `.claude/skills/` |
| `codex` or `agents` | `.agents/skills/` |
| `all` | Both skill locations |

The installer scaffolds a project with `AGENTS.md`, `craft/`, `series/`, `books/`, and `.harness/`. It also creates role definitions and a delegation guide. The target controls the skill tree location. Open the manuscript folder as your project root and start a fresh agent session. Ask the agent to use Plotloom and give it a premise or an editing task.

If your host supports MCP stdio, configure its command as the installed `plotloom` executable and its arguments as `mcp` followed by the absolute path to the manuscript folder. Use the host's configuration documentation for the exact format. MCP is optional.

## Update and troubleshoot

- To update, pull the desired revision in the Plotloom checkout and rerun `python -m pip install .` using the same environment. Rerun the installer in the manuscript folder with the same target. This refreshes the generated skill files, including local edits to those files. Keep custom author guidance in the manuscript's `craft/` files.
- If the command is missing, activate the environment or use the full path to its executable. Start the agent from that environment if it launches tools through its own shell.
- If the host cannot find the skill, check the target folder, project root, and the host's skill discovery settings. Start a fresh session after installation.
- If lint reports an issue, read its file path and message. A scaffold contains planning placeholders. Fill them in as the project advances.

[Back to the README](../README.md)
