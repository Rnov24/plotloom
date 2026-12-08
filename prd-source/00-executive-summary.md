Executive Summary — Agentic Novel-Writing Workspace & Harness (Novel-Harness)
Document ID: NH-PRD-EXEC-001Version: 1.0 (Implementation-Ready Synthesis)Date: 2026-12-08Master Reference: 00-master-prd-agentic-novel-writing-harness.mdSource Corpus: 18/18 Research Reports (R01–R18, 164,246 words across Domains A–F in My drive/0 - PENELITIAN/Novel-harness/)
1. Product Overview & Vision
Novel-Harness is an artifact-based, agent-portable literary production environment designed to equip autonomous AI agents—including Hermes Agent, Claude Code, OpenAI Codex, and compatible reasoning frameworks—with the structural memory, craft discipline, and editorial workflows of professional novelists.

Product Vision: Build an autonomous novel-writing system capable of conceptualizing, architecting, writing, maintaining, evaluating, and revising commercially compelling, emotionally resonant, coherent, and stylistically sophisticated novels across 50,000–500,000+ word horizons.

Unlike prompt-first AI writing chatbots that generate isolated prose into ephemeral chat windows, Novel-Harness treats a novel as a versioned, schema-validated software-like literary repository. Narrative canon, character psychology, epistemic boundaries, temporal causality, and craft rules live in human-readable, Git-tracked Markdown/YAML/JSON artifacts backed by a disposable local index and deterministic validation gates.
2. The Core Problem
Empirical benchmarks across 2023–2026 (R01, R05, R06, R10, R11, R14, R15, R16, R17) prove that unassisted frontier LLMs—and naive multi-agent prompt chains—fail systematically at novel scale:

Context Window Illusion: Nominal 128K–2M windows collapse in effective narrative reasoning between 32K and 64K tokens (R11 — NoLiMa: 11/13 models drop >50% at 32K without literal overlap; TLDM: 0/7 frontier models retain stable storyworld state past 64K; RECON: best non-Oracle ≤22.4% on cascading invalidations).
Linear Continuity Decay & Mid-Book Collapse: Consistency errors scale linearly with length ($r = 0.478\text{–}0.973$, R10 ConStory-Bench), clustering at 40%–60% story position with 29.7%–31.0% setup-to-contradiction gaps. Unassisted LLMs inject +50% to >100% more plot holes than human drafts (R05 FlawedFictions).
RLHF Narrative Flattening & Premature Closure: Post-training collapses stylistic variance by -91% (R15 StyleDistance), cuts thematic motion by -22.2%, suppresses tragic/Oedipus arcs (R01/R06 Tian et al.: 1.3%–1.7% vs. 9.3%–14.6% human), and collapses late-stage suspense (R06 100-Endings: 0.215 LLM vs. 0.607 New Yorker no-rate).
Voice Erasure & Self-Correction Regression: Even explicit "preserve the author's voice" prompts fail across 100% of 39 marker-model pairs (R16 Voice Under Revision, $|d| = 0.60\text{–}1.45$). Ungrounded self-correction overturns valid prose (R16 Huang et al.; Kamoi et al.), and zero-shot LLM-as-a-Judge fails on both creative craft (R15 TTCW $\kappa \le 0.035$) and AI slop (R03/R15 $\kappa \approx 0.0$, span F1 $\approx 0.14$).
Multi-Agent Coordination Collapse: Unconstrained agent swarms incur 41%–86.7% coordination failures (R14 MAST) and 10x higher consistency errors when splitting prose across sequential agents (R13 MUSE: 10.52–13.41 CED vs. 0.520 zero-shot).
3. Proposed Solution & Architectural Pillars
Novel-Harness resolves these failure modes through six research-grounded architectural pillars:

Hybrid Artifact Workspace (R12): Git-tracked Markdown + YAML frontmatter (JSON Schema Draft 2020-12) as canonical truth, paired with a gitignored, deterministically rebuildable WAL-mode SQLite index (FTS5 BM25 + sqlite-vec + bitemporal state tables) for single-author/local deployments, with a pluggable Scale Backend (Postgres+pgvector / Neo4j + HippoRAG 2 PPR) for >200K-word multi-book series (R11, R14).
Four-Tier Stratified Authority & Gated Bidirectionality (R12): Strictly separates immutable Tier 0 rules (AGENTS.md, craft/, series/locked/), Tier 1 cited canon (series/bible/), Tier 2 quarantined plans (books/*/planning/), Tier 3a agent drafts (drafts/), and Tier 3b human-accepted prose (raw/). Agents cannot mutate canon directly; all updates flow through .harness/proposals/ under human-in-the-loop (HITL) sign-off.
Decoupled 4-Tier Narrative Memory & 3-Plane Epistemic Separation (R10, R11): Caps active drafting prompts at ≤32K–64K tokens with static top prefixes capturing 90%–95% provider cache discounts. Separates Canon_True (objective fabula), Belief[char_id] (POV-gated knowledge preventing omniscience bleed), and Syuzhet_Revealed (reader disclosures and Chekhov obligations), updated asynchronously via Two-Speed Post-Chapter Consolidation.
Portable Modular Literary Skills (R13): 18 skills (SKL-001–SKL-018) packaged in the 6-field agentskills.io Portable Core (.agents/skills/), enforcing ≤3 active skills per turn, <500 lines per SKILL.md, and deterministic PEP 723 scripts/ for compute-first validation—paired with thin runtime adapters for Hermes Agent (.hermes/), Claude Code (.claude/), and OpenAI Codex (agents/openai.yaml).
Length-Regime Adaptive Orchestration (R13, R14): Below 10,000 words, runs a single frontier reasoning agent with progressive skills and an isolated Evaluator-Optimizer (max_revisions = 2). At novel scale (10K–100K+ words), activates the 5–2–3 Mediated Hybrid (5 persistent state/verification agents, 2 dynamic roles, 3 progressive skills) with single-writer unified scene drafting, deterministic DAG batching, and Saga compensatory rollback.
Non-Circular Evaluation & Voice-Preserving Editorial Pipeline (R15, R16, R17, R18): Separates bounded Tier 1–2 technical hygiene (deterministic linters, ConStory-Checker CED, DOME TKG, P90 masterwork AI-pattern ceilings) from Tier 3–4 literary merit (epistemology-calibrated verifiers: Cluster 0 Commercial vs. Cluster 1 Literary; 100-Endings forecasting). Enforces a one-way STRUCTURAL_FREEZE gate between Regime A (macro/scene, ≤3 passes) and Regime B (line/copy/proof, ≤3 passes, $\epsilon \in [0.02, 0.03]$, minimal SEARCH/REPLACE variants, human stet locks).
4. Target Users & Differentiation
Primary Users: Independent novelists & serial authors (KU, Royal Road, wide indie), AI-assisted commercial/literary authors, and agentic AI power users running Hermes/Claude Code.
Secondary Users: Fiction-writing studios/IP teams managing multi-book series bibles, and literary editors auditing long-form manuscripts.
Core Differentiation: Unlike consumer wrappers (Sudowrite, Novelcrafter) that rely on prompt templates and flat lore cards, or coding harnesses lacking literary epistemology, Novel-Harness delivers 3-plane epistemic isolation, masterwork-calibrated anti-slop governance (P90), provider-portable Agent Skills, git-auditable surgical diffs, and persona-calibrated commercial/literary diagnostics—while explicitly refusing to output fraudulent "bestseller probability" scores (R17).
5. Product Goals vs. Non-Goals
In Scope (v1.0 & Roadmap)
Explicitly Out of Scope (Non-Goals)
End-to-end novel lifecycle (ideation → architecture → drafting → continuity → editorial → export)
One-click "generate a bestseller" button or binary bestseller prediction scores (R17)
Agent-portable workspace (AGENTS.md, agentskills.io, local MCP server) for Hermes, Claude Code, Codex
Vendor lock-in to a single LLM provider or proprietary binary project format
Persistent 3-plane bitemporal narrative memory & deterministic Layer 1 validators
Autonomous unreviewed canon mutation or unsupervised multi-chapter overwriting
Voice-preserving minimal-diff editorial passes with stet locks and STRUCTURAL_FREEZE
Full-passage autonomous rewrites that overwrite authorial voice (R16)
Export to Markdown, EPUB, DOCX, and print-ready PDF
Built-in publishing storefront, ad-buying automation, or AI audiobook narration (R17)
6. MVP Scope (Phase 1 — End-to-End Single-Novel Vertical Slice)
The MVP proves the complete artifact-first lifecycle on a single novel (up to 80,000–100,000 words) operating locally with Hermes Agent or Claude Code:

Workspace & Storage Core: Canonical novel-workspace/ Git layout, Draft 2020-12 JSON Schemas, .harness/init.sh, Layer 1 deterministic linters (eslint-plugin-markdown-frontmatter-schema, wiki_lint.py), and disposable WAL SQLite index (FTS5 + sqlite-vec + coordinate <= (book, ch) filtering).
Core Portable Skill Spine (12 Skills): SKL-001 through SKL-012 (Ideation, Character Engineering, Worldbuilding, Plot Architecture, Unified Scene Writing, Dialogue, Emotional Storytelling, Prose Composition, Continuity Management, Manuscript Evaluation, Developmental Editing, Line Editing) with .claude/ and .hermes/ thin adapters and local MCP CLI server.
Bounded Working Context & Two-Speed Consolidation: ≤32K–64K prefix-cached prompt assembly, Canon_True / Belief[POV] / Syuzhet_Revealed state tables, ephemeral intra-chapter scratchpad, and async post-chapter consolidator emitting .harness/proposals/ for HITL approval.
Quality & Editorial Gates: Masterwork P90 AI-pattern linter, ConStory-Checker terminal-window CED audit, EditorialIssue tracker, STRUCTURAL_FREEZE gate, and AST + SEARCH/REPLACE proposal review CLI/UI.
Exit Criterion: Successfully architect, draft, validate, and revise a complete ≥50,000-word test novel across Hermes and Claude Code with CED ≤ 2.5 per 10K words (R13), 0 un-focalized Tier 0/3b write violations, 100% schema pass rate, and ≤15% line-edit churn (R16).
7. Key Success Metrics (Summary)
Continuity Integrity: Instance CED ≤ 2.5 per 10K words (MVP target; aspirational ≤ 0.5 per R08 Gate 1); 0% omniscient POV epistemic leaks (R10/R11).
Craft & Anti-Flattening: 0 pathological P90 AI-pattern hits; thematic motion CV drop ≤ 10% vs. baseline; conflict beat ratio ≥ 15% (R13/R15).
Editorial Efficiency: Revision proposal acceptance rate ≥ 65% (hypothesis); max_revisions = 2 deadlock rate < 10%; Cost per accepted 3,000-word chapter ≤ $1.50–$3.00 under heterogeneous routing (R14).
Human Validation: Blinded human reader preference ≥ 60% over unassisted frontier prompting on 20+ page arcs (R14/R15). (Automated scores are strictly diagnostic and never claimed to guarantee commercial bestseller success — R17.)
