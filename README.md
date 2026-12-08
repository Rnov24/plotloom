# Plotloom

Artifact-based agentic novel-writing workspace and harness,
implementing a Phase 1 vertical slice of PRD NH-PRD v1.0
(Drive: `0 - PENELITIAN/Novel-harness/`, extracted in `prd-source/`).

A novel is treated as a versioned, schema-validated repository:
canon in Git-tracked Markdown/YAML/JSON, a disposable SQLite index,
3-plane epistemic memory (Canon / Belief[POV] / Syuzhet), portable
agent skills, deterministic quality gates, and human-approved
promotion of drafts and canon. No agent writes canon directly.

Honest scope: see `docs/IMPLEMENTATION_STATUS.md`. This is the
foundation slice, not the full 8-week Phase 1 and not a finished
50K-word production run.

## Quick start

```sh
uv venv .venv && uv pip install --python .venv/bin/python -e . pytest
.venv/bin/pytest -q

.venv/bin/plotloom init ~/my-novel --title "My Novel"
.venv/bin/plotloom lint ~/my-novel
.venv/bin/plotloom index ~/my-novel
.venv/bin/plotloom search ~/my-novel "harbor ledger" --until book-01/ch-05
.venv/bin/plotloom context ~/my-novel --pov char-elena --at book-01/ch-01
.venv/bin/plotloom review ~/my-novel list
.venv/bin/plotloom validate ~/my-novel SKL-005 scene.md --spec scene.yaml
.venv/bin/plotloom mcp ~/my-novel   # stdio MCP server
.venv/bin/python examples/run_three_chapters.py  # 26-gate E2E run
# LLM pipeline (needs PLOTLOOM_LLM_BASE_URL/_API_KEY/_MODEL):
.venv/bin/plotloom consolidate ~/my-novel books/book-01/raw/ch-01/sc-01-x.md
.venv/bin/plotloom critique ~/my-novel books/book-01/drafts/ch-01/sc-01-x.md
.venv/bin/plotloom revise ~/my-novel books/book-01/drafts/ch-01/sc-01-x.md
```

A generated example lives in `examples/demo-workspace/`.

## Layout

- `src/plotloom/` — CLI, scaffold, schemas, lint, indexer,
  epistemic memory, context assembler, editorial gates, proposals, MCP
- `tests/` — acceptance tests mapped to roadmap ENG tasks
- `prd-source/` — the 9 PRD documents extracted from Google Drive
- `docs/IMPLEMENTATION_STATUS.md` — FR/ENG status, done vs not done
