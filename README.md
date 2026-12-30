# Plotloom

Plotloom is an open-source fiction-writing skill pack and Python CLI for AI coding agents. Use it to plan, draft, critique, revise, and prepare a one-shot, novel, or web serial for release.

For a standalone story, the agent can use Plotloom’s editorial guide directly. For a longer project, Plotloom creates a file-based workspace for the manuscript, story bible, timelines, and revision history. Your agent supplies the model. Plotloom supplies the writing workflow, the context for each scene, and checks you can run from the terminal.

## What the skill does

| Stage | How Plotloom helps |
| --- | --- |
| Plan | Develop a premise, characters with independent motives, a world with rules that affect choices, and a plot that earns its turns. |
| Draft | Give the writer an approved voice guide, a local scene goal, and context filtered to what the point-of-view character knows. |
| Edit | Read from the first paragraph to the ending. Review pacing, continuity, and voice in separate passes. Use evidence from the draft to decide what to revise and what to preserve. |
| Maintain canon | Track established facts, character beliefs, and what the reader has learned. Review proposed changes before applying them to the story bible. |
| Prepare a release | Build digital reading copies and ordered webnovel chapter packs. Follow the production playbook for ebook validation and print layout, covers, and proofs. |

## Quick start

You need Git and Python 3.10 or newer. These commands use a POSIX shell. The installation guide includes Windows instructions.

```sh
git clone https://github.com/Rnov24/plotloom.git
cd plotloom
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
plotloom --help

cd ..
mkdir my-novel
cd my-novel
plotloom install . --target all --title "My Novel"
plotloom lint .
```

Open the **my-novel** folder in your agent host. Start a fresh session and try either request.

> Use Plotloom to write and review a 600-word standalone story about a tailor who recognizes a customer's coat.

> Use Plotloom to help me plan a mystery novel. Set up the story bible, then help me test three approaches to the opening before drafting.

Claude Code reads the installed `.claude/skills/` tree. Codex reads `.agents/skills/`. The latter also provides portable skill files for compatible hosts. Discovery and delegation depend on the host. [Installation, updates, and troubleshooting](docs/INSTALLATION.md)

## Read or run an example

The repository includes *The Harbor Ledger*, a three-chapter mystery excerpt, with its scenes, story bible, and planning artifacts. Start with the [first chapter](examples/three-chapter-run/books/book-01/raw/ch-01/sc-01-arrival.md) or read the [editorial walkthrough](docs/story-audit.md).

Run the scripted workflow demo from the repository checkout with Plotloom installed. It exercises planning, context, validation, review, and export using prepared prose.

```sh
python examples/run_three_chapters.py ../plotloom-demo
```

## Guides

- Follow the skill from opening paragraph through the ending at different story lengths. [Story guide](skills/plotloom/reference/story.md)
- Set the book’s voice and run the scene, critique, and approval loop. [Managed workflow](docs/WORKFLOW.md)
- Prepare print and digital editions or export a webnovel chapter ZIP. [Production playbook](skills/plotloom/reference/export.md)
- See how the skill files, context filters, validators, and CLI fit together. [Architecture](docs/ARCHITECTURE.md)
- Explore the research behind the questions on agency, disclosure, and emotional expression. [StoryScope analysis](docs/storyscope.md)
- Review published sample drafts and the evaluation method. [Creative evaluation](docs/creative-evaluation.md)

## Scope

Plotloom runs locally as a CLI and can expose tools to a host over MCP stdio. The CLI and skills delegate prose judgment to the agent and author. Automated checks cover structure and selected continuity problems. Output quality depends on the model, the manuscript context, and editorial decisions. The repository includes small-model comparisons and scripted workflow exercises. A full-length literary evaluation remains open.

## Contribute

Contributions to craft guidance, reproducible examples, host compatibility, and CLI fixes are welcome. [Contribution guide](CONTRIBUTING.md) · [MIT License](LICENSE)
