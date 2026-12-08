Master Product Requirements Document (PRD): Agentic Novel-Writing Workspace & Harness (Novel-Harness)
Document ID: NH-PRD-MASTER-000Version: 1.0 (Implementation-Ready Synthesis)Date: 2026-12-08Destination: My drive/0 - PENELITIAN/Novel-harness/00-master-prd-agentic-novel-writing-harness.mdSource Corpus: 18/18 Research Modules (R01–R18, 164,246 words across Domains A–F) — 0 missing, 0 inaccessible, 100% audited.

Companion Specification Suite:

00-prd-executive-summary.md (NH-PRD-EXEC-001) — Executive overview, vision, goals, architecture, MVP.
00-prd-architecture-specification.md (NH-PRD-ARCH-002) — Complete 8-layer system architecture, data flows, portability.
00-prd-artifact-data-model.md (NH-PRD-DATA-003) — Workspace directory tree, schemas, 4-tier authority, SQLite index, narrative knowledge model.
00-prd-agentic-skills-catalog.md (NH-PRD-SKL-004) — Complete 18-skill taxonomy (SKL-001–SKL-018) & composition rules.
00-prd-writing-workflows.md (NH-PRD-WF-005) — 16-phase lifecycle, autonomous loops, multi-agent analysis, HITL governance.
00-prd-functional-requirements.md (NH-PRD-FR-006) — Complete 60-item Functional Requirements Catalog (FR-001–FR-060).
00-prd-implementation-roadmap.md (NH-PRD-ROAD-007) — MVP, 4-phase roadmap, dependency-aware backlog, open questions.
00-prd-research-traceability.md (NH-PRD-TRACE-008) — Evidence audit, 8-item contradiction ledger, full traceability matrix, bibliography.


PART I — PRODUCT FOUNDATION
1. Executive Summary
Product Overview: Novel-Harness is an artifact-based, agent-portable literary production workspace and execution harness that equips autonomous AI agents—including Hermes Agent, Claude Code, OpenAI Codex, and compatible reasoning frameworks—with the persistent memory, craft discipline, multi-pass editorial rigor, and quality evaluation systems of professional novelists.
Product Vision: Build an autonomous novel-writing system capable of conceptualizing, architecting, writing, maintaining, evaluating, and revising commercially compelling, emotionally resonant, coherent, and stylistically sophisticated novels across 50,000–500,000+ word horizons.
Core Problem: Existing AI writing chatbots and naive multi-agent prompt chains fail systematically beyond ~10,000 words: effective LLM attention collapses between 32K and 64K tokens (R11), continuity errors scale linearly with length ($r = 0.478\text{–}0.973$, R10), RLHF post-training flattens stylistic variance by -91% and collapses late-stage suspense (R06, R15), explicit "preserve voice" prompts fail across 100% of 39 marker-model pairs (R16), and unconstrained multi-agent swarms suffer 41%–86.7% coordination failures (R14).
Proposed Solution: An 8-layer, Git-tracked Markdown/YAML/JSON artifact workspace paired with a disposable WAL SQLite derived index (and optional Postgres/Neo4j + HippoRAG 2 scale backend), 3-plane bitemporal epistemic memory (Canon_True, Belief[char_id], Syuzhet_Revealed), 18 portable agentskills.io literary skills (SKL-001–SKL-018), length-regime adaptive orchestration (single-agent <10K words; 5–2–3 Mediated Hybrid >=10K words with single-writer unified scene drafting), and a non-circular, voice-preserving Two-Regime editorial pipeline gated by STRUCTURAL_FREEZE and dual-tier Human-in-the-Loop (HITL) controls.
Target Users: Independent novelists and serial authors (KU, Royal Road, wide indie), professional commercial/literary authors, AI-assisted writers, fiction-writing studios/IP teams, and agentic AI enthusiasts operating Hermes/Claude Code.
Product Differentiation: Replaces ephemeral prompt templates and fraudulent "bestseller scores" (R17) with verifiable narrative engineering: 3-plane epistemic isolation (0% POV secret leaks), masterwork-calibrated P90 AI-pattern governance (R13), Git word-level surgical diffs with stet locks (R16), and zero vendor lock-in across agent harnesses and LLM providers (R12, R13).
Core Value Proposition: Cuts long-form editorial defects by 57%–59.6% (R14), eliminates mid-book continuity collapse via bounded <=32K–64K prefix-cached working context (90%–95% cache savings, R11), and preserves human creative authority and authorial voice from seed premise to publication-ready manuscript.
2. Product Philosophy and Design Principles
Artifact-First, Never Prompt-First (R12): Every premise, character sheet, world rule, beat, scene draft, canon proposal, and editorial decision is a versioned, schema-validated plain-text file in Git—never trapped in ephemeral chat history.
Literature-First Craft Grounding (R01–R09): Literary principles (HEXACO/CAPS psychology, Swain Scene/Sequel, Sanderson's Three Laws, Genette focalization, 5-tuple appraisal vectors) are encoded as structured artifacts, validation gates, and modular reference sheets rather than vague adjectives ("write vividly").
Persistent, Epistemically Partitioned Narrative Knowledge (R10, R11): Objective world truth (Canon_True), character-private knowledge (Belief[char_id]), and reader disclosure (Syuzhet_Revealed) are strictly separated across Fabula, Syuzhet, and Transaction timelines.
Agent & Model Portability (R12, R13): Universal literary capabilities live in AGENTS.md, .agents/skills/ (6-field AAIF core), and a local MCP server; framework-specific hooks live in thin .claude/, .hermes/, and agents/openai.yaml adapters; LLMs route via OpenAI /v1-compatible gateways.
Modular, Shallow Skill Architecture (R13): Skills stay <500 lines, <=3 active per turn, flat depth-1 (zero recursive nesting), with deterministic PEP 723 scripts/ handling compute-first validation.
Quality-Driven, Non-Circular Evaluation (R15, R16): Technical hygiene (Tiers 1–2) is gated deterministically; literary merit (Tiers 3–4) uses metadata-blinded, cross-family, epistemology-indexed evaluators and human judgment—never uncalibrated 1–5 Likert LLM self-grading.
Human Creative Authority (R01, R12, R14, R16): Agents propose; humans govern. Tier 0 rules and Tier 3b accepted prose are strictly read-only to agents; canon promotion, STRUCTURAL_FREEZE, stet locks, and Saga rollbacks require explicit human sign-off.
Reversible, Surgical & Auditable Changes (R12, R16): Full-passage autonomous rewrites are prohibited. Edits use AST macro operations or paragraph-scoped SEARCH/REPLACE variants on Git pass branches (*.md diff=prose), with trimmed prose archived in .harness/cuts_archive.md.
3. Problem Statement
Empirical 2023–2026 benchmarks document eight systemic failure modes in current AI novel-writing approaches:

Generic, Homogenized Prose (R03, R15, R16, R17): Post-training collapses cross-story stylistic variance by -91% (R15), suppresses conflict beats from 20% human to 7.7% (R15), and traps dialogue in 75.14% repeated stock templates (R04). Syntax-only slop classifiers outperform lexical features (0.68 vs 0.50 AUROC, R03).
Weak Narrative Architecture & Premature Closure (R01, R05, R06): LLMs inject +50% to >100% more plot holes (R05 FlawedFictions), force Man in a Hole arcs >50% of the time while erasing tragic/Oedipus arcs (1.3%–1.7%, R01/R06), revert nonlinear stories to chronological order ($\tau \approx +0.97$, R05), and collapse late-stage suspense (0.215 vs 0.607 New Yorker no-rate, R06).
Inconsistent Characters & Omniscience Bleed (R02, R10, R11): 17/23 frontier models exhibit significant persona drift (|\Delta| >= 0.30, R02 ContextEcho), RPEval shows GPT-4o at 5.81% in-character consistency vs 71.41% moral alignment (R02), and untyped KGs like Graphiti abstain on 64/64 dramatic irony/epistemic queries (R11 NWM).
Poor Long-Term Continuity (R10, R14): Consistency errors scale linearly with length ($r = 0.478\text{–}0.973$), clustering at 40%–60% story position with 29.7%–31.0% setup-to-contradiction gaps (R10 ConStory-Bench), while all 21 frontier transformers drop -0.18 to -0.21 Plot-Beat F1 by episode 200 (R10 NarrativeWorldBench).
Context Window Illusion & Cache Invalidation (R11): 11/13 frontier 128K+ models drop <50% baseline accuracy at 32K tokens when lexical overlap is removed (NoLiMa), 0/7 retain stable storyworld state past 64K (TLDM), and mutating earlier chapters invalidates 100% of downstream KV cache (R11).
Weak Revision Capabilities & Voice Erasure (R16): Explicit voice-preserving prompts fail across 100% of 39 marker-model pairs (|d| = 0.60–1.45); ungrounded self-correction overturns valid prose; and surrounding prose rewrites mask epistemic drift (+23.3 to +60.0 pp false approval, R16).
Insufficient Literary Judgment (R03, R08, R15, R16): Zero-shot LLM judges fail on creative craft (TTCW $\kappa \le 0.035$), AI slop ($\kappa \approx 0.0$, span F1 0.14), and length-matched preference (WPB 53.9%), while assigning 5.00 ± 0.00 ceiling scores to AI prose (R08/R16).
Fragmented Agent Workflows (R12, R13, R14): Multi-stage prose-splitting multiplies CED 10x (R13 MUSE), unconstrained swarms fail 41%–86.7% of runs (R14 MAST), inline memory writes cause 413-file bloat and 28% fact loss (R11), and pure filesystem grep collapses to 29.7% on paraphrased recall (R12).
4. Product Goals and Non-Goals
Primary Product Goals (v1.0–v1.5):
Enable autonomous, resumable production of coherent 50K–100K+ word novels (and 500K+ multi-book series in v1.5) with Instance CED <= 2.5 (MVP) / <= 0.5 (aspirational) per 10K words and 0% POV epistemic leaks.
Provide a portable Git + SQLite + MCP + agentskills.io workspace running identically across Hermes Agent, Claude Code, and OpenAI Codex.
Support both Architect (outlined) and Gardener (discovery) workflows across Western and non-Western narrative traditions (3-Act, Freytag, Kishōtenketsu, nonlinear).
Protect authorial voice and creative authority via Four-Tier write locks, STRUCTURAL_FREEZE, minimal SEARCH/REPLACE variants, stet locks, and Tier 2 HITL gates.
Maintain sustainable unit economics (~$30–$50 per 100-page draft under heterogeneous routing and 90%–95% prefix caching).
Explicit Non-Goals:
No "Bestseller Probability" Scores (R17): Under a <1% market base rate, 80%-accurate classifiers yield <4% precision; the system will NEVER output binary bestseller predictions.
No Unsupervised End-to-End Publishing: Agents never bypass human sign-off on canon promotion, STRUCTURAL_FREEZE, or final manuscript release.
No Proprietary Binary Lock-In: All canonical artifacts remain open plain-text Markdown/YAML/JSON in Git.
No Full-Passage Autonomous Rewriting: Line and copyediting strictly propose surgical diffs.
No Built-In Ad-Buying, Storefront Distribution, or AI Audiobook Narration (R17: AI narration represents 0.03% of 2025 audio revenue with declining consumer acceptance).
5. Target Users and Use Cases
User Segment
Priority
Core Jobs-to-be-Done
Representative User Journey
Independent Novelists & Serial Authors (KU, Royal Road, Wide)
Primary
Produce 3–6 high-retention books/year without series continuity errors or trope burnout.
Initializes workspace → defines positioning-brief.json & novelty_delta → drafts 80K novel in Architect mode with Ch. 1 retention & hook audits → approves batched canon proposals → exports EPUB/DOCX.
AI-Assisted Commercial & Literary Authors
Primary
Co-write and revise complex novels while strictly preserving personal voice and non-Western/literary structure.
Starts in Gardener mode (--mode gardener) with voice-profile.json → pivots to Architect at Midpoint → runs read-only SKL-010 audit → reviews 2–3 surgical SEARCH/REPLACE variants with stet locks.
Agentic AI Enthusiasts & Harness Builders (Hermes / Claude Code)
Primary
Run long-horizon autonomous coding/reasoning agents on complex creative repositories via CLI/MCP.
Runs novel-harness init, connects local MCP server to Hermes/Claude Code, monitors .harness/scene_queue.json & token cache hits, reviews diffs in Git.
Fiction-Writing Studios & IP Teams
Secondary
Maintain 500K–5M+ word multi-book series bibles across co-authors with spoiler-free recaps and retcon control.
Enables Scale Backend (Postgres/Neo4j + HippoRAG 2 PPR) → generates book-03-recap.md (<= book-02/ch-24) → executes non-destructive TOKI retcon with BFS dirty-chapter queue.
Professional Novel Editors
Secondary
Accelerate developmental/continuity diagnostics on existing 100K-word human manuscripts.
Runs Strategy C (Editorial-Only): bootstraps KG via BookNLP → generates metadata-blinded manuscript-eval.md & root-cause editorial-roadmap.json with zero prose mutations.
6. Competitive and Alternative Landscape
(Grounded in documented system evaluations in R12, R14, R16, R17; avoids unsupported marketing claims.)

Approach / Category
Examples
Strengths
Documented Limitations vs. Novel-Harness
Consumer AI Writing Wrappers
Sudowrite, Novelcrafter (general class)
Accessible UI, basic story bibles & prompt templates.
Prompt-first; lacks 3-plane epistemic isolation, Git word-level diffs, portable agentskills.io CLI/MCP, and deterministic P90/CED CI gates.
Automated Manuscript Diagnostics
Marlowe AI (R17 §6.1)
Fast automated pacing/readability report ($29.95).
"Diagnoses without treating," misses macro POV context via keyword focus, confuses literary originality with structural flaws (R17).
General Coding-Agent Harnesses
Claude Code, Hermes Agent, Codex (R12, R13)
Strong Git/filesystem/MCP execution, subagents, skills.
Zero native literary epistemology (no Fabula/Syuzhet separation, HEXACO/CAPS, P90 prose governance, or STRUCTURAL_FREEZE editorial pipelines).
Research Multi-Agent Story Frameworks
Dramatron, Re3, DOC, DOME, Agents' Room, StoryBox, MAGNET (R14)
Proven algorithmic primitives (TKG, DHO, ReIO, 4-component loop).
Research prototypes lacking portable workspaces, Git HITL governance, cross-framework adapters, or unified editorial revision pipelines.
Novel-Harness (This Product)
Artifact-first Git + SQLite/Scale + MCP + 18 Skills
Combines coding-harness durability with empirically grounded literary craft, 3-plane bitemporal memory, and voice-preserving editorial gates.
Higher initial setup complexity than consumer web chatbots (mitigated by novel-harness init and Phase 2 Web Dashboard).


PART II — PRODUCT ARCHITECTURE
7. High-Level System Architecture
(Full architectural detail and sequence diagrams are maintained in 00-prd-architecture-specification.md.)

flowchart TB
    UI["Layer G: CLI/TUI + Web Dashboard + Dual-Tier HITL"] --> INTEG["Layer H: Hermes / Claude Code / Codex Adapters + Local MCP + LLM Gateway"]
    INTEG <--> ORCH["Layer D: Adaptive 5-2-3 Orchestrator (Macro-SOP + DAG + Saga Durability)"]
    ORCH --> SKILLS["Layer B: 18 Portable agentskills.io Skills (<=3 Active, Depth-1, PEP 723 Scripts)"]
    SKILLS --> LIT["Layer A: Literary Intelligence (Craft, HEXACO/CAPS, Genre/Trope KB, Appraisal)"]
    ORCH <--> MEM["Layer E: Decoupled 4-Tier Memory (<=32K-64K Prefix-Cached + Hybrid RAG + 3-Plane Bitemporal)"]
    ORCH <--> EVAL["Layer F: 4-Tier QA Governance (Layer 1 Immune System + Blinded Critics + Two-Regime Editorial)"]
    MEM <--> ART["Layer C: Git-Tracked Markdown/YAML/JSON Vault + Disposable WAL SQLite (Optional Scale Backend)"]
    EVAL <--> ART
    INTEG <--> ART

Communication Mechanisms: Local MCP Server (2026-07-28 JSON-RPC 2.0) + POSIX CLI scripts for deterministic workspace/KG operations; Dual-Part A2A Artifacts (Part 0 unconstrained Markdown prose + Part 1 Pydantic SceneDelta.v1) between creative workers and auditors; OpenAI /v1-compatible HTTP gateway (OpenRouter / LiteLLM) for heterogeneous model calls.
External Dependencies: Git, Python 3.10+ (uv), SQLite 3.45+ (FTS5/sqlite-vec), Node/ESLint (or Python AJV) for Draft 2020-12 frontmatter linting, OpenAI-compatible LLM API keys; optional Phase 2–3 BookNLP daemon, Temporal/LangGraph, Postgres+pgvector/Neo4j.
8. Core System Layers
A. Literary Intelligence Layer (R01–R09, R17, R18): Read-only static knowledge base (craft/, references/traditions/, Trope KB, Genre Contracts, HEXACO/CAPS & Appraisal specs) separated from procedural skills and mutable state.
B. Agentic Skills Layer (R12, R13): 18 stateless .agents/skills/<name>/ bundles (SKILL.md < 500 lines, 6 AAIF fields, PEP 723 scripts/, 1-level references/, assets/) routed via Tiered Skill Router (<=3 active/turn, Skill++ negative triggers).
C. Artifact & Knowledge Layer (R12, R11, R14): Canonical Git vault implementing 4-Tier Stratified Authority (Tier 0 RO constitution → Tier 1 gated series/bible/ → Tier 2 quarantined planning/ → Tier 3a WIP drafts/ → Tier 3b RO accepted raw/), indexed by disposable WAL SQLite (.index/workspace.sqlite) with optional Scale Backend (>200K words).
D. Orchestration Layer (R13, R14): Length-Regime Adaptive Control-Shell (single agent <10K; 5–2–3 Mediated Hybrid >=10K), bi-phasic coordination (read-only Blackboard β -> β_r + Kahn's DAG 2–10 batching for decoupled worldbuilding/audits; strictly sequential single-writer for prose/canon), and 2-layer durability (checkpoint-replay + Saga C_n..C_1).
E. Context & Memory Layer (R10, R11): Bounded <=32K–64K Tier 0 context assembler (90%–95% static prefix cache), Two-Stage Contextual Hybrid RAG (BM25 + Dense -> RRF -> Cross-Encoder >= 0.20), Dual-Timeline Bitemporal 3-Plane Epistemic Store, optional HippoRAG 2 PPR, and Two-Speed Async Post-Chapter Consolidator.
F. Evaluation & Editorial Layer (R15, R16): 4-Tier CI/CD Governance (Blocking → Delta Regression → 3-Week Anti-Flattening Canary Trend → Human Escalation), metadata-blinded non-conversing critics, STRUCTURAL_FREEZE, and surgical SEARCH/REPLACE GATE-LINE-03.
G. User Interaction Layer (R12, R14, R16, R17): CLI/TUI (MVP) + Web Workspace Dashboard (v1.0) exposing Dual-Tier HITL (Tier 1 creative forks & steering; Tier 2 hard approval interrupts at 4 irreversible boundaries).
H. Integration & Tooling Layer (R12, R13): AGENTS.md + CLAUDE.md shim, thin .hermes//.claude//agents/openai.yaml adapters, Local MCP Server, BookNLP pre-tagger daemon, and EPUB/DOCX/PDF export pipeline.
9. Artifact-Based Workspace Specification
(Complete directory tree, schemas, and SQLite DDL are defined in 00-prd-artifact-data-model.md.)

Directory Tree: Root AGENTS.md (<200 lines), CLAUDE.md (@AGENTS.md), .gitattributes (*.md diff=prose), .schemas/ (12 Draft 2020-12 schemas), .agents/skills/, .harness/ (init.sh, scene_queue.json, progress.txt, decision_log.jsonl, editorial_issues.jsonl, cuts_archive.md, proposals/), .index/workspace.sqlite (gitignored), craft/ (Tier 0 RO), series/locked/ (Tier 0 RO), series/bible/{characters,places,timeline,rules,objects,threads}/ (Tier 1 gated), and books/book-XX/{planning,drafts,raw,outputs}/ (Tiers 2, 3a, 3b).
Naming & Metadata Standards: Strict ASCII kebab-case (char-, loc-, rule-, obj-, thr-, book-XX, ch-YY, sc-ZZ-<slug>.md). Every Tier 1 canon file requires id, type, status, book_scope, chapter_scope, verified, and sources citing books/*/raw/ or locked axioms.
Validation & Recovery: Zero-LLM Layer 1 (eslint-plugin-markdown-frontmatter-schema + wiki_lint.py + recursive CTE staleness propagation) + 5-step crash recovery in .harness/init.sh (clear dead-PID locks → Git orient → tail -n 30 progress.txt + scene_queue.json → revert partial edits → lint & incremental SQLite rebuild).
10. Narrative Knowledge Model
(ER diagram and full YAML/JSON examples are in 00-prd-artifact-data-model.md.)

Represents all 15 narrative entities across 3 Temporal Axes (fabula_time, syuzhet_order, tx_recorded_from/to) and 3 Epistemic Planes:

Canon_True: Objective physical world facts, locations, world rules (world-invariants.json < 1,500 tok), Key-Item FSM (S_i(t) in {active, lost, destroyed, transferred}), and acyclic Fabula DAG (plot-graph.json).
Belief[char_id]: Character-private knowledge (knows | believes_false | suspects | unaware, learned_story_tick) + psych_engine (HEXACO [mean, sd], SDT, Schwartz conflicts, CAPS if-then, Wound/Lie/Want/Need/Truth) + SymbolicThought 7-rule relationships.
Syuzhet_Revealed: Reader disclosure schedule (revealed_book/chapter), obligations.json (<=4 concurrent subplots/arc, Chekhov status candidate -> accepted -> bound -> retired), ADT moral-disposition tallies, and scene_spec (Swain, Event-Indexing, 5-Tuple Appraisal Vector).
11. Context and Memory Architecture
Tier 0 Working Context (<=32K–64K tokens, R11):
Immutable Top Prefix (90%–95% cached): Craft rubric + world-invariants.json + Series Canon + POV ~4K-char verbatim Style Anchor.
Dynamic Middle (<=20, target 5–10 chrono-sorted chunks): POV-filtered Belief[POV] (story_valid <= T_scene, tx_recorded_to IS NULL) + active item_ledger + Contextual Hybrid RAG chunks (BM25 + Dense -> RRF k=60 -> Cross-Encoder >= 0.20).
Volatile Tail: Prior 1–2 scenes verbatim ([2, k-1] / trailing 300w) + ephemeral intra-chapter scratchpad + sc-YY.yaml + ~80-token user-turn identity A-anchor (R02).
Memory Consolidation & Conflict Resolution (R11 §5): Drafting agent is strictly read-only to persistent memory. Post-chapter async Sleep-Time Consolidator executes ADD/UPDATE/DELETE/NOOP, FactTrack pre/post-fact verification, CAHM citation-anchored summaries, and trust-scored sanitization. Conflicts resolve strictly via the 5-Level Deterministic Precedence Hierarchy: (1) Explicit Human Retcon (non-destructive TOKI tombstone) > (2) Active Canon_True > (3) Belief[char] & Syuzhet_Revealed (preserves irony/lies) > (4) Grounded Critic Adjudication > (5) Unstructured Episodic Summaries.
12. Agent Architecture and Portability
Universal Interface: AGENTS.md, .agents/skills/ (6 AAIF fields), PEP 723 CLI scripts/, Local MCP Server (2026-07-28), OpenAI /v1 LLM gateway.
Provider-Specific Adapters:
Hermes Agent: .hermes/skill-bundles/literary-pipeline.yaml (isolates requires_toolsets outside core YAML to avoid Issue #514, R13), skills.write_approval, curator lock.
Claude Code: CLAUDE.md (@AGENTS.md), .claude/settings.json (permissions.deny + PreToolUse), .claude/agents/ (context: fork, maxTurns, worktree).
OpenAI Codex: agents/openai.yaml (allow_implicit_invocation: false, MCP dependency declaration).
Lifecycle, Permissions & Failure Recovery: Agents execute inside bounded turns with explicit allowed-tools and read-only Tier 0/3b ACLs; crashes recover via .harness/init.sh (local) or Temporal/LangGraph checkpoint-replay + Saga C_n..C_1 (scale).


PART III — LITERARY INTELLIGENCE AND SKILLS
13. Literary Intelligence Specification
Translates all 18 research modules into structured, non-redundant system primitives (strictly distinguishing knowledge resources from software tools and validation gates):

Literary Domain
Knowledge Resource (craft/ & references/)
Structured Artifact / Validation Gate
Source
Narrative Theory & Fiction Science
Asymmetric nesting (fluent BG + hierarchical FG); Stokes/Eco paired constraints
craft/constraints.yaml; Saunders energy-leak audit
R01
Character Psychology
HEXACO vs Big Five; CAPS if-then; McAdams 3-level identity; Attachment/IPC
char-<slug>.md psych_engine; SymbolicThought 7-rule validate_kg.py
R02
Prose Craft & Voice
Shklovsky defamiliarization; DLT locality; Gardner 5-level psychic distance; Eliot objective correlative
voice-profile.json; <=4 StyleRemix axes; MUSE P90 linter
R03
Dialogue & Subtext
Stylized Fluency + Gated Non-Fluency; CAT accommodation; ostensive silence
references/dialogue-subtext.md (<=750 tok); ECP; lint_dialogue_tags.py
R04
Plot Architecture
3-Act, Freytag, Kishōtenketsu, 7-Point, Save the Cat!, TRIPOD TP1–TP5
plot-graph.json DAG; obligations.json (<=4 subplots, 20% twist rule)
R05
Scene & Pacing
Swain Scene/Sequel; Genette 5 speeds; 5 Hook Archetypes; archetype mode-mix ratios
sc-YY.yaml (>=2/4 Necessity Gates, 5 Event-Indexing anchors); no-rate >= 0.45
R06
Worldbuilding
Ryan Minimal Departure; Sanderson 3 Laws; Tilly/Pierson/Ostrom; Walton incluing
world-invariants.json (<1,500 tok); CycleDetection & OneToManyConflict
R07
Genre Intelligence
12 Content Genre obligatory scenes; ~70/30 hybrid spine; 3-Layer Trope KB
genre-contract-audit.json; Trope-Inversion novelty_delta
R08, R17
Emotional Architecture
ADT/MADM proportionality; Excitation Transfer (2–5 min); Reagan 6 arcs; kama muta
appraisal_vector (5-tuple); Prepaid-Causality Gate (>=2 setups)
R09
Editorial Principles
EFA/CIEP/Editors Canada 5-layer pass order; HOCs > LOCs; CIEP stet restraint
EditorialIssue (root_cause_id); STRUCTURAL_FREEZE; GATE-LINE-03
R16
14. Complete Agentic Skill Taxonomy (SKL-001–SKL-018)
(Every skill's full 15-field specification—Purpose, Triggers/Exclusions, Inputs, Context, Prerequisites, Procedure, Outputs, Artifacts Read/Modified, Dependencies, Validation, Failure Conditions, Evaluation—is detailed in 00-prd-agentic-skills-catalog.md.)

Core Skills (MVP Mandatory — 12): SKL-001 story-ideation, SKL-002 character-engineering, SKL-003 worldbuilding, SKL-004 plot-architecture, SKL-005 scene-writing, SKL-006 dialogue-subtext, SKL-007 emotional-storytelling, SKL-008 prose-composition, SKL-009 continuity-management, SKL-010 manuscript-evaluation, SKL-011 developmental-editing, SKL-012 line-editing.
Optional / Domain-Specialized Skills (4): SKL-013 genre-positioning-and-tropes, SKL-014 epistemic-syuzhet-scheduler, SKL-015 copyediting-and-proofreading, SKL-016 retention-and-hook-auditor.
Advanced Scale Skills (2): SKL-017 writers-room-ensemble (complexity: ensemble, >=3 actors, N <= 6), SKL-018 series-recap-and-retcon (coordinate recap <= book/ch + TOKI/Saga retcon).
15. Skill Composition and Execution
Discovery & Tiered Routing (R13 §2.1): Tier 1 (N <= 25, default 18 skills) uses deterministic lifecycle-stage pre-filtering + L1 YAML metadata (<=2,500 startup tokens) with Skill++ negative triggers. Tier 2 (N = 12–200) activates SSL bi-encoder (top-k <= 10) + listwise reranker; Tier 3 (N > 200) uses full-body SkillRouter.
Execution Order & Depth-1 Invariant: All skills compose as flat depth-1 DAGs across three strategies (Architect, Gardener, Editorial-Only) with <=3 active skills/turn and <=2 conditional references/ (<=1,500 tok) during SKL-005.
Parallelization & Conflict Handling: Only decoupled tasks parallelize (SKL-002 || SKL-003, Kahn's worldbuilding batches 2–10, read-only parallel critics in SKL-010). Coupled drafting and canon commits run strictly sequentially. Conflicts resolve via the Three-Layer Stack: Structural Stage Isolation → Advisory Skill++ Exclusions → Runtime Schema/Validator Locks + Tier 2 HITL.


PART IV — WRITING WORKFLOWS
16. End-to-End Novel Production Lifecycle (16 Phases)
(Full phase-by-phase I/O, responsible role, artifact, and gate table is in 00-prd-writing-workflows.md.)

Creative Brief & Initial Concept (init.sh, constraints.yaml) → 2. Idea Exploration (SKL-001 Pass 1 + VS, Tier 1 HITL seed pick) → 3. Premise Development (premise-contract.json <= 1,100 tok) → 4. Genre & Audience Positioning (SKL-013, positioning-brief.json) → 5. Story Architecture (SKL-004/014, acyclic plot-graph.json, obligations.json) → 6. Worldbuilding (SKL-003 + 8 Auditors, Tier 2 HITL Canon Freeze, world-invariants.json < 1,500 tok) → 7. Character Development (SKL-002, HEXACO/CAPS, SymbolicThought KG, Voice Anchors) → 8. Narrative Outline (SKL-004 + upstream Dev Editor, Tier 1 Abstract-Act steering) → 9. Chapter Planning (ch-XX-blueprint.md, CBN/CEN, non-repeating Hook Archetype) → 10. Scene Planning (sc-YY.yaml, >=2/4 Necessity Gates, >=2 prepaid setups) → 11. Draft Generation (SKL-005 unified single-pass + <=2 conditional refs + <=1 SKL-008 P90 polish) → 12. Continuity Validation (SKL-009 4-Step Grapher, 10K CED, Tier 2 HITL batched canon commit) → 13. Developmental Editing (SKL-010 RO eval → SKL-011 Regime A <=3 passes → Tier 2 HITL STRUCTURAL_FREEZE) → 14. Line Editing (SKL-012 Regime B <=3 passes, SEARCH/REPLACE variants, GATE-LINE-03, epsilon in [0.02, 0.03]) → 15. Copyediting (SKL-015 on pass/04-copy, style-sheet linter, FActScore on expository claims only) → 16. Final Manuscript Validation (SKL-015 Proofreading + QA Agent ReleaseManifest.v1 + Tier 2 HITL Release Gate → outputs/*.{md,epub,docx,pdf}).
17. Autonomous Writing and Revision Loops
Inner Per-Scene Loop: Plan post-prior-commit → Hydrate Tier 0 (<=32K–64K cached) → Unified single-pass draft (Part 0 MD) + ephemeral scratchpad → T <= 0.1 Part 1 SceneDelta.v1 extraction → Isolated Continuity Audit (<2k tok) → Local forward-repair (max_revisions = 2, <=3 schema retries) OR Tier 2 Saga Rollback interrupt (S_D >= 1) → Batched HITL approval → Async Sleep-Time Consolidation (ADD/UPDATE/DELETE/NOOP + SQLite re-index).
Macro Two-Regime Revision Loop: Regime A (<=3 passes, AST macro ops, decision_log.jsonl anti-oscillation) → One-way STRUCTURAL_FREEZE → Regime B (Line -> Copy -> Proof, <=3 passes/layer, 2–3 SEARCH/REPLACE variants, max_churn_ratio <= 0.15, |d| <= 0.5, halting at epsilon in [0.02, 0.03]). Regime B causal impossibilities emit developmental-escalation.json.
18. Multi-Agent Collaboration
Comparative Analysis (R13, R14): Unconstrained peer swarms fail 41%–86.7% of runs and amplify errors 17.2x; lock-free CRDTs introduce 5%–10% semantic conflicts and +39.4% slowdown on coupled prose; splitting single-scene prose across sequential agents multiplies CED 10x. Conversely, single generalists suffer linear decay (r = 0.973) above ~10K–15K words.
Committed Architecture: Length-Regime Adaptive 5–2–3 Mediated Hybrid. <10K words = Single Frontier Reasoning Agent + SKILL.md + isolated verifier. >=10K words = 5 persistent agents (Chief Author, Character Specialist, Continuity Auditor, Developmental Editor, QA Agent), 2 dynamic roles (Story Architect, single-writer Scene Writer), and 3 progressive skills (Worldbuilding, Prose Stylist, Line Editor), with non-conversing metadata-blinded critics and heterogeneous model routing (~$30/100p baseline, R14).
19. Human-in-the-Loop (HITL) Design
Required (Tier 2 Hard Interrupts): (1) Canon Bible Freeze, (2) Batched Chapter-End Canon Commits (proposals/ -> series/bible/), (3) Draft Promotion (drafts/ -> raw/) & STRUCTURAL_FREEZE, (4) Saga Rollback (C_n..C_1), (5) Budget caps, max_revisions = 2 deadlocks, Final Release Gate.
Optional (Tier 1 Creative Steering): 2–3 causally grounded premise/turning-point forks (R01), Abstract-Act direction, Gardener/Architect toggle, stet_lock tags, sample-scene sandboxing, slow-track literary overrides.
Unnecessary (Autonomous): Layer 1 schema/wiki linting, SQLite WAL indexing, <=3 syntax retries, single-pass P90 filter-verb cleanup (SKL-008), silent mechanical copyedit typo fixes.


PART V — FUNCTIONAL, UX, AND INTEGRATION REQUIREMENTS
20. Functional Requirements Catalog (FR-001–FR-060)
(Complete 60-row catalog with User Stories, Inputs/Outputs, Dependencies, Acceptance Criteria, Priorities, and Research Traceability is in 00-prd-functional-requirements.md.)

Subsystem A — Literary Intelligence (FR-001–FR-008): Paired Constraint Engine (P0), Character psych_engine (P0), SymbolicThought 7-Rule KG (P1), Multi-Tradition Structural Templates (P0), Bounded Style Control & Voice Profile (P1), 5-Tuple Appraisal Compiler (P1), Genre Contract & Trope KB (P2), Stage 1 Positioning Brief (P2).
Subsystem B — Agentic Skills (FR-009–FR-016): AAIF 6-Field Core (P0), PEP 723 CLI Contract (P0), <=3 Skill & Depth-1 Guard (P0), Tiered Router & Skill++ Exclusions (P0), 3-Stage Trust Gate (P1), Unified SKL-005 (P0), SKL-017 Ensemble (P2), Held-Out Skill Regression Guard (P2).
Subsystem C — Artifact Workspace (FR-017–FR-024): Git Scaffolding & init.sh (P0), Layer 1 Frontmatter/Wiki-Lint (P0), 4-Tier Authority Enforcement (P0), Disposable WAL SQLite Index (P0), Recursive CTE Staleness (P0), Staged .harness/proposals/ (P0), mkdir Lock & git worktree (P1), JSON Work Queue & Progress Log (P0).
Subsystem D — Memory & Context (FR-025–FR-032): Dual-Timeline Bitemporal Store (P0), 3-Plane Epistemic Isolation (P0), <=32K–64K Prefix-Cached Assembler (P0), Two-Stage Contextual Hybrid RAG (P0), Key-Item FSM & Obligations (P0), Two-Speed Async Consolidator (P0), Register-Scoped Compression (P1), Optional Scale Backend / HippoRAG 2 PPR (P2).
Subsystem E — Orchestration (FR-033–FR-040): Adaptive 5–2–3 Orchestrator (P1), Macro-SOP State Machine & Stall Timers (P0), Kahn's DAG & Read-Only Blackboard (P1), Heterogeneous Role-Model Routing (P0), Dual-Part A2A Handoff (P0), max_revisions = 2 Circuit Breaker (P0), Checkpoint-Replay & Saga Rollback (P1), Gardener-to-Architect Pivot (P1).
Subsystem F — Evaluation & Editorial (FR-041–FR-048): Masterwork P90 & LAMP Linter (P0), 10K Terminal-Window CED & DOME Audit (P0), Blinded Critic Suite & DeCRIM (P0), Two-Regime Editorial & STRUCTURAL_FREEZE (P0), Surgical Proposal Engine & GATE-LINE-03 (P0), Anti-Flattening Canary & 100-Endings (P1), Epistemology-Indexed Verifiers (P2), Decision Log & Anti-Oscillation (P0).
Subsystem G — UX & HITL (FR-049–FR-054): Dual-Mode CLI (P0) + Web Dashboard (P1), Tier 2 HITL Review Queue (P0), Timeline/DAG/Epistemic Explorer (P1), Turning-Point Creative Fork UI (P1), Agent Activity/Cost/Canary Console (P1), Revision History & Cuts Archive UI (P1).
Subsystem H — Integrations (FR-055–FR-060): Local MCP Server & Thin Adapters (P0), OpenAI /v1 Gateway (P0), Persistent BookNLP Daemon (P1), Publishing Export Pipeline (P1), External Research Vault (P2), Diegetic Attachment Safety Boundary (P1).
21. User Interface and Experience Requirements
Novel-Harness provides a CLI/TUI-first MVP (FR-049 P0) for agentic power users and a Web Workspace Dashboard (FR-049 P1) backed directly by the Git repo and .index/workspace.sqlite (zero proprietary cloud lock-in):

Project Dashboard: Active phase, word-count progress vs. target_words, prefix-cache hit rate, cumulative spend vs. budget cap, open P0–P3 EditorialIssue counts, and Anti-Flattening Canary health (FR-053).
Novel Workspace & Artifact Explorer: Tree navigation organized by Authority Tier (Tier 0 RO badges, Tier 1 Canon, Tier 2 Plans, Tier 3a Drafts, Tier 3b Accepted raw/) with stale: true indicators (FR-021, FR-049).
Manuscript Editor & Review Queue: Split-pane prose editor with word-level / CriticMarkup diff preview, 1-click variant selection (v1_tight / v2_minimal), stet_lock toggles, and batched Tier 2 HITL approval for .harness/proposals/ (FR-050).
Character, World & Timeline Browsers: Inspect psych_engine profiles, SymbolicThought relationship graphs, Canon_True vs. Belief[char] epistemic matrices, Fabula vs. Syuzhet timelines, and open obligations.json threads (FR-051).
Agent Activity, Skill & Task Management: Live view of .harness/scene_queue.json, active <=3 skills per turn, trust-gate hashes, and 1-click rollback via Revision History & .harness/cuts_archive.md (FR-054).
22. Integration Requirements
Integration
Mandate
Specification & Research Grounding
Hermes Agent
Mandatory (MVP)
AGENTS.md auto-load + .hermes/skill-bundles/ (requires_toolsets outside core YAML) + Local MCP client (R12, R13).
Claude Code
Mandatory (MVP)
CLAUDE.md (@AGENTS.md) + .claude/settings.json (permissions.deny, PreToolUse) + .claude/agents/ + Local MCP (R12, R13).
OpenAI Codex / Compatible Agents
Mandatory (v1.0)
AGENTS.md + agents/openai.yaml (allow_implicit_invocation: false) + Local MCP (R13).
LLM Providers (Gateway)
Mandatory (MVP)
OpenAI /v1-compatible gateway (OPENAI_BASE_URL / OPENAI_API_KEY); OpenRouter zero-ops default (<$3,600/mo), self-hosted LiteLLM optional (>=$3,600/mo), preserving Gemini/Anthropic/OpenAI prefix-cache headers (R11, R12).
Filesystem & Git
Mandatory (MVP)
POSIX filesystem + Git with .gitattributes (*.md diff=prose), branch-per-pass (pass/01-dev..05-proof), pre-commit Tier 0/3b hooks, and git worktree (2–4 workers) (R12, R16).
Search, Retrieval & Vector Store
Mandatory (MVP)
Embedded WAL SQLite (FTS5 BM25 + sqlite-vec cosine, graceful FTS5 fallback) + local/API cross-encoder (BGE-Reranker-v2-M3) (R11, R12).
Scale Vector/Graph DBs
Optional (v1.5)
Postgres + pgvector and/or Neo4j + HippoRAG 2 passage-linked PPR strictly for >200K-word multi-book series or multi-user studios (R11, R12, R14).
BookNLP Daemon
Optional (v1.0)
Persistent local MCP pre-tagger (<500ms warm) with lightweight regex/NER fallback for MVP (R13).
External Research Sources
Optional (v1.5)
Read-only ingestion of Markdown/PDF/URL notes into series/research/ with provenance links (R07, R12).
Publishing / Export Formats
Mandatory (v1.0)
Clean export of books/*/raw/ to .md, EPUBCheck-valid .epub, standard-manuscript .docx, and print-ready .pdf (R12).


PART VI — NON-FUNCTIONAL REQUIREMENTS, CONSTRAINTS & RISKS
23. Non-Functional Requirements (NFR-001–NFR-015)
(Targets supported by research benchmarks are labeled Empirical; proposed engineering targets requiring validation are explicitly labeled Hypothesis.)

ID
Category
Requirement & Measurable Target
Basis
Source
NFR-001
Reliability
Zero silent canon mutations; >=99% deterministic Layer 1 gate repeatability; 100% deadlock termination at max_revisions = 2.
Empirical
R12, R14
NFR-002
Performance (Retrieval)
Local Contextual Hybrid RAG (BM25 + Dense -> RRF -> Cross-Encoder) completes in <250ms p95 (~82ms benchmark median); recursive 3-hop staleness CTE <50ms; .harness/init.sh incremental startup <5s on 100K-word repo.
Empirical / Hypothesis
R11 §3.3, R12
NFR-003
Scalability
Local SQLite profile supports 50K–200K words (<=500 files) with flat memory footprint (<=32K–64K working context); optional Scale Backend (Postgres+pgvector/Neo4j + HippoRAG 2 PPR) scales to 500K–5M+ words (5+ books).
Empirical
R11 §6.1, R12 §8
NFR-004
Portability
100% of .agents/skills/* pass skills-ref validate with zero framework-specific keys; identical core workspace executes on Hermes Agent, Claude Code, and Codex via thin adapters.
Empirical
R12 §9.2, R13 §3.3
NFR-005
Maintainability
Every SKILL.md <500 lines; AGENTS.md <200 lines; disposable .index/workspace.sqlite rebuilds bit-for-bit deterministically from Git; plain-text Markdown ensures 20-year format longevity.
Empirical
R12 §3, §5, R13
NFR-006
Security
Dual-boundary Tier 0/3b write protection (harness ACL + Git hook); 3-stage Skill Supply-Chain Trust Gate (skills-ref, sandboxed --dry-run, SHA-256 pinning + SkillSpector prompt-injection scan); API keys never committed to Git.
Empirical
R12 §7.1, R13 §3.3
NFR-007
Privacy & IP
Local-first Git storage; Zero Data Retention (ZDR) gateway routing supported (OpenRouter ZDR / self-hosted LiteLLM); non-regurgitative StyleRemix/voice-profile abstraction aligned with Kadrey v. Meta (2025) & Bartz v. Anthropic (2025).
Empirical / Legal
R03 §6.4, R12 §9.3
NFR-008
Data Integrity
Atomic mkdir write-locks + WAL SQLite ACID transactions + Git atomic commits; non-destructive bitemporal tombstoning (tx_recorded_to = NOW(), preserving 100% historical audit accuracy vs 42% on destructive overwrite).
Empirical
R10 §2, R12 §7.2
NFR-009
Observability
Structured JSONL telemetry for every LLM turn (model, role, tokens, cache-read %, latency, cost), skill invocation, CED score, and 3-week Anti-Flattening Canary trend.
Hypothesis
R14, R15 §7.4
NFR-010
Recoverability
Local crashes recover cleanly via 5-step .harness/init.sh with zero lost accepted scenes; server workflows resume via Temporal/LangGraph checkpoints with zero duplicate upstream LLM calls; Saga C_n..C_1 cleanly retracts aborted cross-chapter commits.
Empirical
R12 §7.4, R14 §6.2
NFR-011
Cost Efficiency
Static top-prefix ordering achieves >=80% cache-read hit rate (90%–95% provider discount); heterogeneous role routing targets <= $1.50–$3.00 per accepted 3,000-word chapter (~$30–$50 per 100-page draft, baseline anchored to MAGNET ~$30/100p).
Empirical / Hypothesis
R11 §2.1, R14 §7.3
NFR-012
Voice Fidelity
Line-editing passes maintain `
d
<= 0.5on protected author stylometric markers andmax_churn_ratio <= 0.15 (0 stet_lock` violations).
NFR-013
Epistemic Hygiene
0% leakage of unrevealed Canon_True or withheld_in_syuzhet facts into limited-POV drafting prompts.
Empirical
R10 §3, R11 §4.3
NFR-014
Usability (HITL)
Batch canon reviews at chapter boundaries (never per-sentence micromanagement); CLI/UI renders word-level prose diffs (*.md diff=prose).
Empirical
R14 §6.3, R16 §5.2
NFR-015
Safety (Diegetic)
Zero parasocial reinforcement or sycophantic dependency framing in user-facing assistant meta-turns (CoMPASS boundary).
Empirical
R09 §9.4
24. Technical Constraints and Trade-offs
Git Single-Repo vs. Client-Server DB (R12 §10): Git + WAL SQLite gives zero-ops portability and clean word-diffs for solo authors and small teams (<=4 concurrent worktrees), but multi-author studios exceeding Git merge capacity must flip to Postgres + pgvector (supported via Layered Storage Abstraction).
Prefix-Cache TTL vs. Slow Multi-Agent Audits (R11 §2.1): Anthropic's 5-minute TTL expires during slow critique loops; keeping the static prefix strictly immutable and upgrading to 1-hour cache writes (2.0x write, 0.1x read) resolves this at slight upfront write cost.
Closed-Weight Model Limits (R02 §9, R14 §5.2): Proprietary APIs (e.g., Claude) do not expose raw token logprobs or weight-level activation clamping (Assistant Axis). The harness therefore relies on user-turn ~80-token A-anchors, DualMem/Bitemporal memory, and an optional secondary 30B open-weight logprob pass for Shannon-entropy anomaly triggers.
BookNLP Fidelity on Non-Normative Fiction (R13 §4.1): BookNLP drops to 0.74–0.77 F1 on experimental/FID fiction; gating unquoted narration via pov_character_id to Layer B and treating BookNLP event diffs as advisory warnings prevents false-positive blocks.
Writers' Room Cost vs. Ensemble Fidelity (R12 §9.1): Multi-actor character simulation costs ~10x a single pass; restricting SKL-017 strictly to complexity: ensemble (>=3 characters) scenes captures the fidelity gain without blowing budgets.
25. Failure Modes and Risk Management
Failure Mode
Root Mechanism
Research Anchor
Deterministic Mitigation Strategy
Hallucinated Canon
Unverified LLM prose assertions silently written into Story Bible
R10, R11, R12
Read-only drafting agent; async SKL-009 staging to .harness/proposals/ citing raw/ only; Tier 2 HITL approval gate (FR-022, FR-030).
Context Contamination / Omniscience Bleed
Future-book facts or unrevealed Canon_True leaked into POV prompt
R10, R11, R12
SQLite coordinate filter <= (book, ch) + 3-Plane Belief[POV] hard filter (learned_story_tick <= T_scene) (FR-026, FR-028).
Memory Corruption & Poisoning
Inline agent overwrites, destructive updates, or unverified injections (>95% persistence)
R10, R11
Bitemporal TOKI tombstoning (tx_recorded_to), source_chunk_id provenance, FactTrack pre/post-fact checks, trust-scored sanitization (FR-025, FR-030).
Contradictory Artifacts
Tier 1 bible citing Tier 2 plans; orphaned links; stale downstream scenes
R12
Zero-LLM eslint + wiki_lint.py blocking acyclic tier violations; recursive CTE staleness flagging (FR-018, FR-021).
Agent Race Conditions
Unlocked concurrent file appends or lock-free CRDT semantic clashes (5–10%)
R12, R14
Reject CRDTs for agent prose; atomic mkdir .locks/vault-write.lock, git worktree (2–4 workers), single-writer prose/canon locks (FR-023, FR-034).
Repetitive Writing & Generic Prose
RLHF typicality bias (-91% style var, 75.14% dialogue templates, 3x trigram rep)
R04, R06, R15
Verbalized Sampling (1.6–2.1x), Character prohibitions (-10 pp AIGC), ~4K verbatim Style Anchors, P90 linter, Anti-Flattening Canary (FR-005, FR-041, FR-046).
Endless Revision Loops & Overediting
Unbounded self-critique, A -> B -> A oscillation, intrinsic self-correction regression
R14, R16
Hard max_revisions = 2 circuit breaker, <=3 passes/regime, epsilon in [0.02, 0.03] stopping, decision_log.jsonl hash lock (FR-038, FR-045, FR-048).
Unintended Manuscript Overwrites
Agent mutating accepted prose or locked world laws
R12, R16
Dual-boundary permissions.deny + Git pre-commit hook on Tier 0 (series/locked/, craft/) and Tier 3b (books/*/raw/) (FR-019).
Provider / Harness Incompatibility
Framework-specific YAML keys breaking skills-ref (Issue #514) or hardcoded SDKs
R12, R13
Strictly 6-field AAIF .agents/skills/ core + isolated .hermes//.claude//agents/ adapters + OpenAI /v1 gateway (FR-009, FR-055, FR-056).
Token & Cost Escalation
Full-book context stuffing, prefix cache invalidation, homogeneous frontier MAS
R11, R14
Hard <=32K–64K Tier 0 cap, immutable top prefix (90–95% cache), heterogeneous model routing, user-configured budget cap Tier 2 interrupt (FR-027, FR-036, FR-053).


PART VII — EVALUATION AND SUCCESS
26. Literary Quality Evaluation Framework
Novel-Harness implements a Four-Tier Quality Ontology (R15 §1.1) that strictly separates automated deterministic/proxy checks from human literary judgment:

Quality Dimension
Automated Deterministic / Proxy Signal
Human Judgment / Escalation Role
1. Continuity & World Integrity
10K terminal-window ConStory-Checker CED (<=2.5 MVP / <=0.5 asp.); DOME 5-rule TKG; Key-Item FSM (S_i(t)); CycleDetection (R10, R14, R15).
Multi-hop FABLES disputes (0.582 F1 ceiling) & intentional twist vs. error adjudication.
2. Character Believability
HEXACO/CAPS ledger compliance; SymbolicThought 7-rule KG; 0% Belief[POV] leaks; CharacterRM (r=0.631) advisory (R02, R15).
Level-3 multi-chapter narrative-identity arc coherence & psychological resonance.
3. Narrative Coherence & Plot Effectiveness
Acyclic plot-graph.json; before_state != after_state; >=2/4 Scene Necessity Gates; <=4 open subplots; >=2 prepaid setup nodes (R05, R06, R09).
Thematic payoff, moral complexity, and structural originality (STRUCTURAL_FREEZE).
4. Prose Quality & Originality
MUSE P90 masterwork AI-pattern linter (<=23% alert rate); LAMP 7-idiosyncrasy flags; DLT locality; voice-profile.json drift `
d
5. Dialogue Quality
Tag density & -ly linter; ECP 0% echoing check; subtext displacement audit (R04, R13).
Natural rhythm, authentic subtext, and interpersonal tension.
6. Emotional Resonance
5-Tuple Appraisal Vector compliance; NRC-VAD arousal/valence-span; Reagan 6-arc shape (R09, R15).
Genuine kama muta, eudaimonic appreciation, and Aesthemos/NES reader response.
7. Genre & Reader Engagement
100% obligatory-scene mapping; Ch. 1 <150w orient/hook; Hook Archetype rotation; 100-Endings no-rate >= 0.45 (R06, R08, R17, R18).
Persona fit (Cluster 0 Commercial vs. Cluster 1 Literary) & blinded reader preference panels.

Mandatory Evaluation Guardrails (R15, R16, R17): (1) Zero holistic 1–5 Likert LLM-as-a-Judge gates; (2) Strict authorship & metadata blinding (+14–16% VSR defense); (3) Quarantine provenance detectors (Binoculars/Pangram) from quality gates; (4) Never claim automated quality scores predict commercial bestseller status (R17: <4% precision under <1% base rate).
27. Product Success Metrics (KPIs)
KPI
MVP Target (Phase 1)
v1.0 Production Target
Measurement Method
Status
Narrative Continuity Error Rate (CED)
<= 2.5 / 10K words
<= 0.5 / 10K words
10K terminal-window ConStory-Checker + human spot-audit
Empirical Anchor (R08, R13)
Epistemic Leak Rate
0%
0%
Automated Belief[POV] & withheld_in_syuzhet audit
Empirical (R10, R11)
Character & Item Consistency
>= 95% Key-Item FSM
>= 98% Key-Item FSM
item_ledger + SymbolicThought 7-rule validation
Empirical (R10)
Revision Proposal Acceptance Rate
>= 60%
>= 70%
Logged ApprovalResponse.v1 ratio (approve / total)
Hypothesis
Human Editorial Intervention Frequency
Batched at chapter/gate only
< 15% manual prose rewrites
Git diff attribution (human vs. agent lines in raw/)
Hypothesis
Skill Execution Success Rate
>= 92% first-pass schema
>= 96% first-pass schema
.harness/ telemetry (exit 0 / total invocations)
Empirical Anchor (R14)
Context Retrieval Accuracy
>= 85% hit@10
>= 90% hit@10
Golden-novel retrieval test suite (paraphrased callbacks)
Empirical Anchor (R11, R12)
Manuscript Completion Rate
>= 80% (50K+ test runs)
>= 92% (100K+ runs)
End-to-end pipeline completion without fatal deadlock (R13)
Hypothesis
Cost per Accepted 3K-Word Chapter
<= $3.00
<= $1.50
Gateway billing log (heterogeneous routing + 90% cache)
Empirical Anchor (R14)
Blinded Reader Preference
>= 55% vs. unassisted LLM
>= 65% vs. unassisted LLM
IPW Bradley-Terry blinded A/B (n >= 785 pairs for Δ=0.05, R15)
Empirical Design (R15)
28. Testing and Benchmark Strategy
Unit Tests: All PEP 723 scripts/*.py (--dry-run, exit codes 0/1/3), JSON Schema Draft 2020-12 validators, SymbolicThought 7-rule KG logic, Key-Item FSM transitions, and recursive CTE staleness queries.
Integration Tests: End-to-end MCP tool calls across both Hermes Agent and Claude Code against the same Git repo; dual-boundary Tier 0/3b write-denial verification; OpenAI /v1 prefix-cache hit verification.
Artifact Validation Tests: Synthetic fixtures testing broken wiki-links, illegal Tier 1→2 citations, uncited canon, kebab-case violations, world-invariants >= 1,500 tokens, and stet_lock breaches.
Skill Tests & Regression Suites: skills-ref validate CI check; 3-stage Supply-Chain Trust Gate; held-out .jsonl golden-scene regression suite preventing prompt-update degradation (FR-016, R14, R15).
Agent Workflow & Durability Tests: Simulated worker crashes mid-chapter verifying .harness/init.sh 5-step recovery and LangGraph Command(resume=...) zero-duplicate-call replay; synthetic max_revisions = 2 deadlock circuit-breaker tests; Saga C_n..C_1 rollback verification.
Long-Context & Continuity Benchmarks: Synthetic 100K-word prefix injection tests (ConStory-Bench style) verifying >=95% contradiction recall without judge saturation; FANToM leave-and-rejoin epistemic isolation suite (0% leak); non-destructive bitemporal retcon tests (100% historical accuracy).
Human Literary Evaluation & Blinded Reader Preference Studies: Calibrated expert panels (10–20 burn-in stories, 80% mediated consensus, TTCW binary rubric, R15 §6.4) + disaggregated Cluster 0 (Commercial) and Cluster 1 (Literary) IPW Bradley-Terry blinded comparisons (R15 §2.3).


PART VIII — DELIVERY AND IMPLEMENTATION
29. MVP Definition
(Full MVP table, phase breakdown, and dependency-aware backlog are in 00-prd-implementation-roadmap.md.)

The MVP (Phase 1, Weeks 1–8) delivers a complete, local end-to-end vertical slice capable of taking a single 50K–100K-word novel from seed premise to line-edited manuscript across Hermes Agent and Claude Code:

Essential (In MVP): Git novel-workspace/ + 12 JSON Schemas + init.sh, Layer 1 Immune System, WAL SQLite index (FTS5 + sqlite-vec + bitemporal 3-plane state), <=32K–64K Prefix-Cached Tier 0 Assembler + Contextual Hybrid RAG + Async Consolidator, Local MCP Server + .claude//.hermes/ adapters + OpenAI /v1 gateway, 12 Core Portable Skills (SKL-001–SKL-012), Macro-SOP + heterogeneous routing + max_revisions = 2, P90 Linter, 10K CED Auditor, Blinded Critics, STRUCTURAL_FREEZE, GATE-LINE-03, and CLI HITL Review Queue.
Deferred Post-MVP: Web Dashboard & Visual DAG/Timeline UI (Phase 2), Temporal/LangGraph + Saga server (Phase 2), Persistent BookNLP daemon (Phase 2), Anti-Flattening Canary dashboard & EPUB/PDF export (Phase 2), Scale Backend / HippoRAG 2 PPR & SKL-013–SKL-018 (Phase 3), Multi-author studio & LoRA distillation (Phase 4).
30. Development Roadmap
Phase 1 — MVP Local Harness (Weeks 1–8): All 29 P0 FRs; exit on verified 50K+ word novel run across Hermes & Claude Code with CED <= 2.5, 0 Tier 0/3b leaks, <=15% line churn.
Phase 2 — v1.0 Production & Web UI (Weeks 9–16): All 19 P1 FRs (5–2–3 Orchestrator, Temporal/LangGraph + Saga durability, Web Dashboard, BookNLP daemon, SymbolicThought KG, Copyedit/Proof, EPUB/DOCX/PDF export, Canary Telemetry); exit on 100K-word run with >=50% annotation reduction vs. baseline and verified crash-recovery.
Phase 3 — v1.5 Series Scale & Commercial/Genre Suite (Weeks 17–24): All 12 P2 FRs (Postgres+pgvector/Neo4j + HippoRAG 2 PPR, SKL-013–SKL-018, Epistemology-indexed blind A/B verifiers, Held-out Skill Regression Guard); exit on 3-book (250K+ word) series recap/retcon & >=60% blinded human preference.
Phase 4 — v2.0 Studio & Ecosystem (Weeks 25+): Multi-author RBAC, self-hosted LiteLLM gateway (>$3,600/mo), fine-tuned StyleRemix/Character LoRAs, signed community skill registry.
31. Implementation Backlog
Structured into 5 dependency-ordered Epics (ENG-101 through ENG-506 in 00-prd-implementation-roadmap.md):

Epic 1 (Weeks 1–2): Workspace scaffolding, 12 JSON Schemas, Layer 1 Immune System, Dual-boundary ACLs, WAL SQLite index & init.sh.
Epic 2 (Weeks 2–4): Bitemporal 3-plane engine, Key-Item FSM, Two-Stage Contextual Hybrid RAG, Tier 0 Prefix-Cached Assembler, Async Sleep-Time Consolidator.
Epic 3 (Weeks 3–6): Local MCP Server, .hermes//.claude//agents/ adapters, Core Skills SKL-001–SKL-012 + PEP 723 scripts, Tiered Skill Router.
Epic 4 (Weeks 6–8): Macro-SOP State Machine, heterogeneous routing, 10K CED & DOME auditors, Blinded Critics, Two-Regime Editorial Engine (STRUCTURAL_FREEZE, GATE-LINE-03), CLI HITL Queue, 50K-word MVP validation run.
Epic 5 (Weeks 9–24): Temporal/LangGraph + Saga, Web Dashboard, BookNLP daemon, Anti-Flattening Canary, Export Pipeline, Scale Backend + SKL-013–SKL-018.
32. Open Questions and Decisions
Non-English / Cross-Lingual Calibration (R01, R15): Prototype P90 AI-pattern thresholds, Maisto stylometry, and StyleDistance floors on Indonesian and non-English literary corpora before enabling hard gates outside English.
BookNLP + pov_character_id FID Routing (R13): Prototype on 20 high-FID literary scenes to measure Layer B routing precision.
100-Endings Compute Budget at Novel Scale (R06, R08): Provisional decision restricts forecasting to 20 fast-model continuations at act/midpoint boundaries until cost/precision curves are validated on 100K-word manuscripts.
Fiction Calibration of max_churn_ratio = 0.15 & epsilon in [0.02, 0.03] (R16): Validate both provisional thresholds against 50 human-edited fiction chapters.
Contextual Hybrid RAG vs. HippoRAG 2 Crossover (R11): Provisional crossover at 200K words (or mystery-genre flag); benchmark head-to-head on NovelQA at equalized token budgets.
5+ Book Series Bible Partitioning (R12): Provisional support for optional books/<id>/local-bible/ for single-book minor NPCs to prevent Git merge contention.
33. Research Traceability Matrix & Contradiction Summary
(Full 18-report evidence audit, 8-row Contradiction Resolution Ledger, and complete FR/NFR-to-Research Traceability Matrix are in 00-prd-research-traceability.md.)

Coverage: 18/18 reports (R01–R18, 164,246 words) fully synthesized with zero missing or fabricated sources.
8 Major Cross-Report Contradictions Explicitly Resolved: (C1) SQLite vs. Neo4j vs. HippoRAG 2 → Layered Storage Abstraction; (C2) Single-Agent vs. MAS → Length-Regime Adaptive 5–2–3 Hybrid with Single-Writer Prose; (C3) Pass Caps (1 vs 2 vs 3) → Scope-Tiered Bounds (<=1 polish, max_revisions=2 inner loop, <=3 macro regime); (C4) LLM-as-Judge vs. Deterministic/Trained RMs → 4-Tier Governance banning zero-shot Likert; (C5) Architect vs. Gardener → Dual-Mode Pipelines with mid-novel pivot; (C6) Commercial Convention vs. Literary Originality → Stage 1/2 Layer Separation + Cluster 0/1 Routing; (C7) Voice-Preserving Prompts vs. RLHF Normalization → Structural Minimal-Diff + |d|<=0.5 + stet_lock; (C8) Cliffhangers vs. Delayed Return → 5-Archetype Rotation pairing micro-closure + macro-curiosity.


PART IX — APPENDICES
Appendix A — Glossary of Terms
AAIF Portable Core: 6-field agentskills.io YAML frontmatter standard (name, description, license, compatibility, metadata, allowed-tools) passing skills-ref validate across agent harnesses.
Bitemporal State: Storing facts across Story/Valid Time (fabula), Discourse Time (syuzhet), and Transaction Time (tx_recorded_from/to for non-destructive retcons).
CED (Consistency Error Density): Continuity contradictions per 10,000 words (ConStory-Bench).
ECP (Egocentric Context Projection): Projecting shared dialogue logs into each character's SELF vs. PARTNER view to eliminate multi-agent echoing (82% -> 0%).
Fabula vs. Syuzhet: Chronological in-world event order (fabula) vs. narrative presentation order (syuzhet).
FID (Free Indirect Discourse): Unquoted third-person narration infused with a focalizer's subjective voice and beliefs (routed to Layer B Epistemic plane).
HEXACO / CAPS: 6-factor personality model (adding Honesty-Humility) paired with Mischel-Shoda Cognitive-Affective Processing System if-then situational signatures.
P90 Masterwork Baseline: MUSE Appendix F calibration flagging 20 AI-pattern families strictly above the 90th percentile of 31 human masterworks (23% alert rate, dialogue dashes exempt).
stet_lock: Editorial directive ("let it stand") protecting an author-approved span from automated agent modification.
STRUCTURAL_FREEZE: One-way editorial gate locking scene AST order and SHA-256 hashes (structural-signoff.json) before Regime B micro-editing begins.
Appendix B — Architecture, Data Model & Workflow Diagrams
High-Level 8-Layer System Architecture: See Section 7 (above) and 00-prd-architecture-specification.md §1.1.
Context Assembly & Post-Chapter Consolidation Sequence: See 00-prd-architecture-specification.md §3.
15-Entity Narrative Knowledge Model ER Diagram: See 00-prd-artifact-data-model.md §3.
Inner Per-Scene Writing, Continuity & Saga State Machine: See 00-prd-writing-workflows.md §2.1.
Appendix C — Canonical Workspace Tree & Representative Schemas
Full Directory Tree: See 00-prd-artifact-data-model.md §1.
Character Sheet (psych_engine + state_deltas + epistemic_ledger), scene_spec YAML, EditorialIssue JSON, RevisionProposal JSON, and WAL SQLite DDL: See 00-prd-artifact-data-model.md §4–§5.
Appendix D — Production Skill Specification Example (SKL-005: scene-writing, R13 §7.2)
---
name: scene-writing
description: Drafts narrative fiction scenes from structured scene cards and external Story Bible state while enforcing POV, tense, beat progression, and word-count bounds. Use when writing a new scene or rewriting a draft against an updated scene card.
license: MIT
compatibility: Python 3.10+ (uv) for scripts/check_scene_card_compliance.py.
metadata:
  domain: creative-writing
  stage: drafting
  spec-version: "1.0"
  state-contract: "series/bible/"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---
# Scene Writing
- **Use** to compose unified single-pass scene prose from a validated `sc-YY.yaml`; **do NOT use** for macro outlining (`plot-architecture`), canon mutation (`continuity-management`), or line polish (`line-editing`).
- **Workflow:** (1) Hydrate Tier 0 cached prefix + POV-filtered `Belief[POV]` + `<=10` chrono chunks + trailing 300w; (2) Load `<=2` conditional `references/` (`<=1,500` tok); (3) Draft complete unconstrained Markdown prose (`Part 0`) to `books/<id>/drafts/ch-XX/sc-YY.md`; (4) Run `uv run scripts/check_scene_card_compliance.py --scene sc-YY.md --card sc-YY.yaml --mode architect`.
Appendix E — Requirement ID Index
Functional Requirements: FR-001–FR-008 (Literary Intelligence), FR-009–FR-016 (Agentic Skills), FR-017–FR-024 (Artifact Workspace), FR-025–FR-032 (Memory & Context), FR-033–FR-040 (Orchestration), FR-041–FR-048 (Evaluation & Editorial), FR-049–FR-054 (UX & HITL), FR-055–FR-060 (Integrations & Publishing) — 60 total (29 P0, 19 P1, 12 P2).
Non-Functional Requirements: NFR-001–NFR-015 — 15 total.
Agentic Skills: SKL-001–SKL-012 (Core), SKL-013–SKL-016 (Optional), SKL-017–SKL-018 (Advanced) — 18 total.
Appendix F — Source Research Bibliography (R01–R18)
All 18 primary research reports in My drive/0 - PENELITIAN/Novel-harness/: R01 01-science-of-exceptional-fiction.md | R02 02-character-psychology-and-engineering.md | R03 03-prose-craft-and-literary-voice.md | R04 04-dialogue-and-subtext-engineering.md | R05 05-story-architecture-and-plot-engineering.md | R06 06-scene-engineering-and-pacing.md | R07 07-worldbuilding-and-fictional-universes.md | R08 08-genre-intelligence-and-conventions.md | R09 09-emotional-architecture-and-reader-psychology.md | R10 10-long-form-narrative-continuity.md | R11 11-narrative-memory-and-context-engineering.md | R12 12-artifact-based-workspace-architecture.md | R13 13-agentic-literary-skills-engineering.md | R14 14-multi-agent-novel-orchestration.md | R15 15-literary-evaluation-and-quality-assurance.md | R16 16-editorial-intelligence-and-revision.md | R17 17-commercial-fiction-and-bestseller-intelligence.md | R18 18-reader-experience-and-retention-engineering.md.
