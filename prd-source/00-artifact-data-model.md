Artifact & Narrative Knowledge Data Model — Novel-Harness
Document ID: NH-PRD-DATA-003Version: 1.0Date: 2026-12-08Master Reference: 00-master-prd-agentic-novel-writing-harness.mdPrimary Grounding: R02, R05, R06, R07, R09, R10, R11, R12, R13, R14, R16, R17
1. Artifact-Based Workspace Directory Tree
All canonical project files live in a Git-tracked plain-text repository (novel-workspace/). Derived indices, write-locks, and parallel worktrees are strictly gitignored and deterministically rebuildable (R12 §5).

novel-workspace/
├── AGENTS.md                           # Tier 0: Canonical root instructions (<200 lines, static)
├── CLAUDE.md                           # Thin shim containing `@AGENTS.md` (Claude Code compat)
├── .gitattributes                      # `*.md diff=prose` for word-level Git diffs (R16)
├── .gitignore                          # Ignores .index/workspace.sqlite*, .locks/, .worktrees/
├── eslint.config.mjs                   # Glob-mapped JSON Schema Draft 2020-12 frontmatter linting
├── .claude/
│   ├── settings.json                   # permissions.deny over series/locked/ & books/*/raw/
│   └── agents/                         # Thin Claude Code subagent adapters (continuity-auditor.md)
├── .hermes/
│   └── skill-bundles/                  # Hermes toolset gates & <=3-skill bundles (literary-pipeline.yaml)
├── .agents/
│   └── skills/                         # AAIF 6-field Portable Core (SKL-001..SKL-018)
│       └── <skill-name>/{SKILL.md, scripts/, references/, assets/}
├── .schemas/                           # Canonical JSON Schemas (Draft 2020-12)
│   ├── base-frontmatter.schema.json
│   ├── premise-contract.schema.json
│   ├── character.schema.json           # Includes psych_engine (HEXACO/CAPS) + epistemic_ledger
│   ├── world-invariants.schema.json    # Hard <1,500-token budget + Sanderson costs
│   ├── plot-graph.schema.json          # Fabula DAG + Syuzhet order + intent frames
│   ├── scene-spec.schema.json          # Swain + Event-Indexing + 5-Tuple Appraisal Vector
│   ├── obligations.schema.json         # Chekhov props, promises, open threads (<=4 active/arc)
│   ├── state-ledger.schema.json        # 3-plane bitemporal facts + Key-Item FSM S_i(t)
│   ├── editorial-issue.schema.json     # Root-cause-linked issue tracker + stet_lock
│   ├── revision-proposal.schema.json   # Tier 1 AST macro ops + Tier 2 SEARCH/REPLACE variants
│   ├── positioning-brief.schema.json   # Stage 1 cover/blurb/BISAC/comp contract
│   └── scene-queue.schema.json         # Machine-readable work queue
├── .harness/                           # Long-running execution & recovery harness
│   ├── init.sh                         # 5-step idempotent startup, lint, & SQLite rebuild
│   ├── scene_queue.json                # Structured JSON work queue (replaces Markdown TODOs)
│   ├── progress.txt                    # Append-only session handoff log (read tail -n 30)
│   ├── decision_log.jsonl              # Append-only editorial & canon decisions (anti-oscillation)
│   ├── editorial_issues.jsonl          # Active EditorialIssue tracker
│   ├── cuts_archive.md                 # Reversible parking lot for trimmed prose (R16)
│   ├── scripts/                        # Deterministic CLI validators & indexers
│   └── proposals/                      # Staged canon promotion diffs awaiting Tier 2 HITL
├── .index/                             # Derived, disposable, gitignored
│   └── workspace.sqlite                # WAL-mode FTS5 + sqlite-vec + bitemporal/staleness tables
├── craft/                              # Tier 0: Authorial craft, voice profile, genre rules (RO)
│   ├── voice-profile.json              # Author-anchored stylometric baseline (R16)
│   ├── style-sheet.md                  # Descriptive fiction style sheet & dialect exceptions
│   ├── constraints.yaml                # Paired negative/positive constraints (Stokes/Eco, R01)
│   └── positioning-brief.json          # Target persona, BISAC, cover/blurb contract (R17)
├── series/                             # Tier 0 & Tier 1: Cross-book canonical source of truth
│   ├── index.md                        # Auto-generated OKF v0.3 catalog
│   ├── locked/                         # Tier 0: Immutable world laws, refrains, axioms (RO)
│   │   └── world-invariants.json       # Always-active <1,500-token world constraints (R13)
│   └── bible/                          # Tier 1: Six Creader domains (canon-only, cited)
│       ├── index.md
│       ├── characters/                 # char-<slug>.md (Fixed Facts + Deltas + Epistemic + Voice)
│       ├── places/                     # loc-<slug>.md
│       ├── timeline/                   # tl-<era-or-book>.md + bitemporal event log
│       ├── rules/                      # rule-<slug>.md (Sanderson costs & failure modes)
│       ├── objects/                    # obj-<slug>.md (Key-Item FSM S_i(t))
│       └── threads/                    # thr-<slug>.md + obligations.json
└── books/                              # Tier 2 & Tier 3: Per-book execution scopes
    └── book-01/
        ├── AGENTS.md                   # Optional book-scoped instructions
        ├── index.md                    # Auto-generated book catalog
        ├── planning/                   # Tier 2: Quarantined plans (cannot be cited by Tier 1)
        │   ├── premise-contract.json
        │   ├── plot-graph.json         # Fabula DAG + Syuzhet schedule
        │   ├── beat-sheet.json         # Genre-parameterized turning points (TP1..TP5)
        │   ├── structural-signoff.json # STRUCTURAL_FREEZE lock + scene text hashes (R13/R16)
        │   └── ch-01/
        │       ├── ch-01-blueprint.md
        │       └── sc-01-harbor-arrival.yaml
        ├── drafts/                     # Tier 3a (WIP): Agent-writable scene drafts
        │   └── ch-01/
        │       └── sc-01-harbor-arrival.md
        ├── raw/                        # Tier 3b (Accepted): Human-finalized prose (RO)
        │   └── ch-01/
        │       └── sc-01-harbor-arrival.md
        └── outputs/                    # Compiled exports (.md, .epub, .docx, .pdf, recap.md)
2. File Taxonomy, Naming & Four-Tier Authority Policy
2.1 Naming & Addressing Conventions (R12 §5–6)
Non-Entrypoint Filenames: Strictly lowercase ASCII kebab-case (^[a-z0-9]+(-[a-z0-9]+)*\.(md|json|yaml)$). Uppercase is reserved exclusively for agent entrypoints (AGENTS.md, CLAUDE.md, SKILL.md).
Lexicographical Narrative Scopes: Zero-padded indices (book-01, ch-01..ch-99, sc-01-<slug>.md) guarantee deterministic chronological sorting across filesystems and SQLite coordinate queries (<= book-01/ch-05).
Typed Entity Prefixes: char-, loc-, rule-, obj-, thr-, evt-, prop-, iss- match YAML frontmatter id verbatim.
Dual-Layer Addressing: Human-friendly wiki-links ([[char-elena-rostova]]) paired with canonical repo-relative paths and frontmatter id validated by wiki_lint.py.
2.2 Four-Tier Stratified Authority & Source-of-Truth Policy (R12 §6.2)
Authority Tier
Workspace Paths
Agent Write Policy
Citation / Precedence Rules
Tier 0 (Immutable Constitution)
AGENTS.md, craft/, series/locked/
Strictly Read-Only (permissions.deny + Git/CI)
Highest invariant authority (after explicit Human Retcon). Static mid-session for 90%–95% KV prefix caching.
Tier 1 (Canonical Hub)
series/bible/**
Gated Write Only (via HITL-approved .harness/proposals/)
Every status: canon assertion MUST cite a books/*/raw/ source_chunk_id or status: locked axiom. Cannot cite Tier 2 plans.
Tier 2 (Quarantined Plans)
books/*/planning/**
Agent Read-Write (schema-validated)
Hypotheses and schedules (status: planned). Locked post-STRUCTURAL_FREEZE (structural-signoff.json).
Tier 3a (Active WIP)
books/*/drafts/**
Agent Read-Write (single-writer lock)
Draft prose under active generation or editorial proposal staging.
Tier 3b (Accepted Canon Prose)
books/*/raw/**
Strictly Read-Only once promoted by Human
Authoritative verbatim source for provenance locators, CAHM summaries, and Contextual Hybrid RAG indexing.
3. Narrative Knowledge Model (Entity-Relationship Architecture)
Novel-Harness models 15 core narrative entities across three temporal axes (Fabula/Story Time, Syuzhet/Discourse Time, Transaction/Retcon Time) and three epistemic planes (Canon_True, Belief[char_id], Syuzhet_Revealed) (R05, R10, R11).

erDiagram
    SERIES ||--o{ BOOK : contains
    SERIES ||--o{ CHARACTER : defines
    SERIES ||--o{ LOCATION : defines
    SERIES ||--o{ WORLD_RULE : enforces
    SERIES ||--o{ OBJECT_ITEM : tracks
    SERIES ||--o{ THEME_MOTIF : weaves
    BOOK ||--o{ CHAPTER : structures
    CHAPTER ||--o{ SCENE : contains
    BOOK ||--o{ PLOT_THREAD : schedules
    PLOT_THREAD ||--o{ OBLIGATION : tracks
    SCENE ||--o{ EVENT_NODE : dramatizes
    EVENT_NODE }o--o{ EVENT_NODE : "causal_parent_of (DAG)"
    CHARACTER ||--o{ RELATIONSHIP_EDGE : "connects (SymbolicThought 7-Rule)"
    CHARACTER ||--o{ EPISTEMIC_BELIEF : "holds (Belief[char_id])"
    EVENT_NODE ||--o{ CANON_FACT : "mutates (Canon_True bitemporal)"
    SCENE ||--o{ SYUZHET_DISCLOSURE : "reveals (Syuzhet_Revealed)"
    OBJECT_ITEM ||--o{ ITEM_STATE_DELTA : "transitions S_i(t)"
3.1 Representation of the 15 Core Narrative Concepts
Series & Books: Hierarchical containers (series/index.md, books/book-XX/) with coordinate addressing (book-XX/ch-YY/sc-ZZ) and optional books/<id>/local-bible/ partitioning for minor single-book NPCs in 5+ book series (R12 §8.1).
Characters: Four-part file (series/bible/characters/char-<slug>.md) uniting Fixed Facts, psych_engine (HEXACO [mean, sd], SDT needs, Schwartz value conflicts, CAPS if-then signatures, Wound/Lie/Want/Need/Truth, R02/R13), state_deltas, epistemic_ledger, and verbatim voice_anchors (~4K-char Style Anchor, R11/R12).
Relationships: Directed/undirected edges in the SymbolicThought KG enforcing 7 formal logic rules (Symmetry, Inversion, Composition, Hierarchy, Incompatible, Asymmetric, Exclusive) plus continuous (anxiety, avoidance) attachment and IPC (agency, communion) coordinates (R02 §8).
Locations: Spatial nodes (loc-<slug>.md) with sensory anchors, Henry Jenkins spatial storytelling affordances, and travel-time/geography constraints (R07, R10).
World Rules & Narrative Constraints: Always-active series/locked/world-invariants.json (<1,500 tokens, Sanderson hard costs & failure modes, R07/R13) + craft/constraints.yaml pairing preclude (anti-RLHF/anti-cliché) and promote rules (R01).
Events & Timelines: Dual-timeline event nodes storing fabula_time (chronological in-world tick, acyclic) separately from syuzhet_order (discourse presentation sequence) and tx_recorded_from/to (bitemporal retcon audit, R05/R11).
Plot Threads & Obligations: obligations.json tracking setups (chekhov_prop, foreshadow_clue, promise, subplot), status (candidate -> accepted -> bound -> retired), camouflage_function, and target_payoff_window, capped at ≤4 concurrent active subplots per arc (R05, R11).
Chapters & Scenes: ch-XX-blueprint.md (Macro TP anchor, CBN/CEN, non-repeating Hook Archetype) + sc-YY.yaml (scene_spec encoding Swain Goal-Conflict-Outcome, Zwaan 5 Event-Indexing anchors, 5-tuple Appraisal-and-Tension Vector, prose-mode mix, and exit state updates, R06/R09).
Themes & Motifs: Tracked in series/bible/threads/ and Pattern Ledgers with recurring symbolic imagery anchors (R11).
Canon & Character Knowledge States (3-Plane Epistemic Separation):
Canon_True: Objective physical world state (story_valid_from/to, tx_recorded_from/to). Never injected raw into limited-POV drafting.
Belief[char_id]: Per-character epistemic tuples (char_id, fact_id, status: knows | believes_false | suspects | unaware, learned_story_tick, source_chunk_id). Hard-filtered to learned_story_tick <= T_scene at draft time.
Syuzhet_Revealed: Tracks (fact_id, revealed_book, revealed_chapter) and reader ADT moral-disposition tallies (R09/R11), enabling engineered dramatic irony (Canon_True != Belief[POV]).
4. Representative Artifact Schemas (JSON / YAML)
4.1 Character Sheet Frontmatter (series/bible/characters/char-elena-rostova.md, R02, R12, R13)
---
id: char-elena-rostova
type: character
status: canon
book_scope: series
chapter_scope: ch-05
verified: 2026-12-08
sources:
  - ref: books/book-01/raw/ch-01/sc-01-harbor-arrival.md#p04
    note: Introduces wound, maritime idiom, and compass possession
psych_engine:
  arc_type: positive
  wound: "Abandoned at sea during the 1894 mutiny"
  lie: "Trusting any institutional authority guarantees betrayal"
  want: "Recover the sealed ledger to clear her brother's name"
  need: "Accept interdependent alliance to dismantle the syndicate"
  hexaco_dist: { H: [0.72, 0.12], E: [0.45, 0.18], X: [0.38, 0.22], A: [0.31, 0.20], C: [0.84, 0.10], O: [0.68, 0.15] }
  caps_rules:
    - if: "perceived_betrayal_or_control"
      then: "reactive_coldness_and_clipped_clauses"
  voice_register: ["clipped maritime syntax", "zero bureaucratic jargon", "understated somatic tells"]
  prohibitions: ["never gives didactic speeches", "never begs for validation"]
state_deltas:
  - at: book-01/ch-05
    field: inventory
    op: ASSERT
    value: obj-cracked-compass
    source: books/book-01/raw/ch-05/sc-02-archive-break-in.md#p18
epistemic_ledger:
  - fact_id: fact-harbor-ledger-forged
    status: knows
    learned_at: book-01/ch-05
    source: books/book-01/raw/ch-05/sc-02-archive-break-in.md#p22
  - fact_id: fact-marcus-works-for-ministry
    status: unaware
    learned_at: null
---
4.2 Scene Specification (books/book-01/planning/ch-05/sc-02-archive-break-in.yaml, R06, R09, R13)
scene_id: book-01/ch-05/sc-02
chapter_position: CPN
archetype: investigation
event_index:
  pov_character: char-elena-rostova
  time_anchor: "Day 4, 23:40 (Fabula Tick 104)"
  location: loc-ministry-archive
  transition_bridge: "Summary (2 sentences from harbor alley)"
dramatic_contract:
  pov_goal: "Extract the 1894 cargo manifest before the night watch rotates"
  tension_mechanism: dramatic_irony
  active_obstacle: "The ledger drawer is wax-sealed with Marcus's private signet"
  before_state: "Elena assumes the forgery was purely clerical"
  after_state: "Elena realizes an insider protected the syndicate; flees empty-handed with the compass"
  outcome_type: no_and
appraisal_vector:
  target_hope: 0.35
  target_fear: 0.78
  epistemic_asymmetry: "Reader knows Marcus tipped the watch; Elena does not"
  valence_contrast: -0.45
  mixed_affect_goal: tragic_irony
  prepaid_setup_nodes: ["evt-b01-c01-03", "evt-b01-c03-07"]
information_economy:
  revealed_in_scene: ["fact-harbor-ledger-forged"]
  withheld_deliberately: ["fact-marcus-works-for-ministry"]
  erotetic_question_opened: "Who gave Marcus the archive key?"
pacing_and_modes:
  narrative_speed: scene
  target_word_count: 1650
  mode_mix_pct: { action: 45, dialogue: 20, reflection: 15, description: 15, exposition: 5 }
craft_flags:
  dialogue_dominant: false
  high_emotion: true
active_entity_ids: ["char-elena-rostova", "loc-ministry-archive", "obj-cracked-compass"]
4.3 Editorial Issue & Surgical Revision Proposal (R16 §6.2)
{
  "issue_id": "ISS-2026-0412",
  "pass_layer": "developmental",
  "severity": "must",
  "blast_radius": "chapter",
  "symptom": "Pacing sags across Ch. 7 Scenes 2-3",
  "root_cause_id": "RC-019",
  "target_nodes": ["book-01/ch-07/sc-02", "book-01/ch-07/sc-03"],
  "style_sheet_ref": "craft/style-sheet.md#elena-voice",
  "status": "open",
  "stet_lock": false,
  "critic_provenance": ["critic_plot_v2", "critic_pacing_v2"],
  "acceptance_test": "before_state != after_state AND causal_parent_verified"
}

{
  "proposal_id": "PROP-088",
  "issue_id": "ISS-2026-0412",
  "tier": "micro_patch",
  "target_node": "book-01/ch-07/sc-02#p14",
  "micro_variants": [
    {
      "variant_id": "v1_tight",
      "search_anchor": "Elena felt betrayed as she watched the harbor lights fade.",
      "replace_block": "Elena shut the ledger. Across the basin, the harbor lamps went out one by one.",
      "rationale": "Eliminates abstract mood label ('felt betrayed') and filter verb ('watched') via objective correlative."
    },
    {
      "variant_id": "v2_minimal",
      "search_anchor": "Elena felt betrayed as she watched the harbor lights fade.",
      "replace_block": "Elena watched the harbor lights go out, her thumb pressing the cracked brass bezel.",
      "rationale": "Preserves cadence while replacing emotion label with somatic anchor."
    }
  ]
}
5. Disposable SQLite Derived Index Schema (.index/workspace.sqlite, R12 §3)
Running in WAL mode (.sqlite, -wal, -shm) with incremental SHA-256 content-hash invalidation:

files(path PK, mtime, size, content_hash, authority_tier, book_scope, chapter_scope)
chunks(chunk_id PK, file_path FK, paragraph_range, situating_header, raw_text, token_count, book_num, ch_num)
chunks_fts (SQLite FTS5 virtual table over situating_header + raw_text for BM25 exact noun/alias matching)
chunks_vec (sqlite-vec float32 embeddings with graceful fallback to FTS5 if unavailable)
bitemporal_facts(fact_id, plane CHECK(plane IN ('Canon_True','Belief','Syuzhet_Revealed')), subject_id, predicate, object_val, story_valid_from, story_valid_to, tx_recorded_from, tx_recorded_to, source_chunk_id)
item_ledger(item_id, state CHECK(state IN ('active','lost','destroyed','transferred')), holder_id, at_coord, source_chunk_id)
dependency_edges(src_path, tgt_path, edge_type) (drives recursive CTE staleness propagation setting stale: true when an upstream canon file changes).
6. Versioning, Validation & Crash Recovery (R12 §7, R16 §5.2)
Git Branch-per-Pass & Word-Level Diffs: Active editorial passes run on isolated branches (pass/01-dev through pass/05-proof) with .gitattributes (*.md diff=prose) enabling git diff --word-diff.
Two-Layer Validation:
Layer 1 (Zero-LLM Immune System): eslint-plugin-markdown-frontmatter-schema (AJV Draft 2020-12) + wiki_lint.py (broken links, acyclic tier hygiene, uncited Tier 1 canon, kebab-case, world_invariants < 1,500 tok, <=4 open threads, before_state != after_state).
Layer 2 (Semantic + HITL): Isolated Continuity Auditor checks drafts/ and .harness/proposals/; Human sign-off gates drafts/ -> raw/ and proposals/ -> series/bible/.
5-Step Crash Recovery Protocol (.harness/init.sh):
Clear stale .locks/vault-write.lock if owner PID is dead (kill -0).
Orient via git status --short and git log --oneline -20.
Read tail -n 30 .harness/progress.txt and load .harness/scene_queue.json.
Revert partial/invalid uncommitted edits (git checkout -- <path>) or complete valid commits.
Run skills-ref validate, npx eslint, wiki_lint.py --strict, and rebuild_index.py --incremental --generate-catalogs.
