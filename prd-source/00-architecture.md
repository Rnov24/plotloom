System Architecture Specification — Agentic Novel-Writing Workspace & Harness
Document ID: NH-PRD-ARCH-002Version: 1.0Date: 2026-12-08Master Reference: 00-master-prd-agentic-novel-writing-harness.mdPrimary Grounding: R01, R02, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15, R16
1. Architectural Overview & Design Mandate
Novel-Harness is architected as an 8-layer, artifact-centric, agent-portable literary production system. Every architectural decision resolves empirically documented LLM failure modes at novel scale (50K–500K+ words): context rot above 32K–64K tokens (R11), linear continuity decay (R10), multi-agent coordination collapse (R14), instruction-hierarchy breakdown under co-loaded skills (R13), and RLHF stylistic flattening (R15, R16).
1.1 High-Level System Architecture
flowchart TB
    subgraph UI["Layer G: User Interaction & HITL Oversight"]
        CLI["CLI / Terminal TUI"]
        WEB["Workspace Dashboard & Review UI"]
        HITL["Dual-Tier HITL Gates (Director Steering + Approval Interrupts)"]
    end

    subgraph INTEG["Layer H: Agent Portability & Integration Boundary"]
        AD_HERMES["Hermes Adapter (.hermes/)"]
        AD_CLAUDE["Claude Code Adapter (.claude/)"]
        AD_CODEX["Codex / Generic Adapter (agents/openai.yaml)"]
        MCP["Local MCP Server (2026-07-28) + POSIX CLI"]
        GW["OpenAI-Compatible LLM Gateway (OpenRouter / LiteLLM)"]
    end

    subgraph ORCH["Layer D: Orchestration Layer (Length-Regime Adaptive)"]
        CTRL["Chief Author / Control-Shell (Deterministic Macro-SOP + DAG)"]
        EXEC["5-2-3 Hybrid Workers (Single-Writer Unified Drafting + Parallel Audits)"]
        SAGA["Durability & Recovery (Checkpoint-Replay + Saga Rollback)"]
    end

    subgraph SKILLS["Layer B: Agentic Skills Layer (agentskills.io Portable Core)"]
        ROUT["Tiered Skill Router (<=3 Active Skills/Turn)"]
        CORE["18 Modular Skills (SKILL.md + PEP 723 scripts/ + references/ + assets/)"]
    end

    subgraph LIT["Layer A: Literary Intelligence Layer"]
        CRAFT["Tier 0 Craft & Genre Rules (craft/, references/traditions/)"]
        PSYCH["Character Psych Engine (HEXACO/CAPS) & Appraisal Vectors"]
        TROPE["3-Layer Trope KB & Market Positioning Contracts"]
    end

    subgraph MEM["Layer E: Context & Memory Layer (Decoupled 4-Tier Hybrid)"]
        T0["Tier 0: Bounded Working Context (<=32K-64K, 90-95% Prefix Cached)"]
        T12["Tier 1-2: Contextual Hybrid RAG (BM25+Dense+RRF+Cross-Encoder) + Optional HippoRAG 2 PPR"]
        BITEMP["3-Plane Bitemporal State (Canon_True / Belief[char] / Syuzhet_Revealed)"]
        ASYNC["Two-Speed Sleep-Time Consolidator (ADD/UPDATE/DELETE/NOOP)"]
    end

    subgraph EVAL["Layer F: Evaluation & Editorial Layer"]
        L1["Layer 1 Immune System (Zero-LLM Schema, Wiki-Lint, P90 AI-Pattern, DOME TKG)"]
        L2["Layer 2 Isolated Critics (10K CED, 100-Endings, Epistemology-Indexed RMs)"]
        ED["Two-Regime Editorial Engine (Regime A -> STRUCTURAL_FREEZE -> Regime B)"]
    end

    subgraph ART["Layer C: Artifact & Knowledge Layer (Single Source of Truth)"]
        GIT["Git-Tracked Markdown + YAML/JSON Vault (Tiers 0, 1, 2, 3a, 3b)"]
        SQL["Disposable WAL SQLite Index (.index/workspace.sqlite: FTS5 + sqlite-vec)"]
        SCALE["Optional Scale Backend (Postgres+pgvector / Neo4j for >200K / Studios)"]
    end

    UI --> INTEG
    HITL <--> CTRL
    INTEG <--> ORCH
    INTEG <--> MCP
    ORCH --> SKILLS
    SKILLS --> LIT
    ORCH <--> MEM
    ORCH <--> EVAL
    MEM <--> ART
    EVAL <--> ART
    MCP <--> ART
    ORCH --> GW
2. Core System Layers: Responsibilities & Interfaces
Layer A — Literary Intelligence Layer (R01–R09, R17, R18)
Responsibility: Encodes domain-verified literary craft, narratology, cognitive psychology, genre contracts, and commercial positioning as structured, static knowledge resources—strictly separated from procedural skill logic and mutable manuscript state (R13).
Key Submodules:
Narratology & Structural Templates: Three-Act, Freytag 5-Act, Kishōtenketsu, 7-Point, Save the Cat!, TRIPOD TP1–TP5, Swain Scene/Sequel, Genette 5 narrative speeds (R05, R06).
Psychological & Affective Engines: HEXACO [mean, sd] + CAPS if-then rules (R02), 5-tuple Appraisal-and-Tension Vector (R09), Reagan 6 macro-emotional arcs (R01, R09), ADT/MADM moral-disposition rules (R09).
Craft & Register Libraries: StyleRemix bounded orthogonal axes (≤4 active, R03), Stylized Fluency with Gated Non-Fluency & CAT accommodation (R04), Sanderson's 3 Laws & Ryan's Minimal Departure (R07), 12 Content Genre Contracts & 3-Layer Trope KB (R08), Stage 1/Stage 2 commercial funnel rules (R17, R18).
Interface: Read-only Markdown/JSON reference assets under craft/ (Tier 0) and .agents/skills/*/references/ (1-level deep, ≤750 tokens per conditional sheet).
Layer B — Agentic Skills Layer (R12, R13)
Responsibility: Packages executable literary procedures as portable, stateless agentskills.io skill bundles (.agents/skills/<name>/).
Invariants:
Strictly 6 AAIF core YAML frontmatter fields (name, description, license, compatibility, string-only metadata, allowed-tools) passing skills-ref validate (R13).
SKILL.md capped at <500 lines (<5,000 tokens); ≤3 active skills per turn (R13 SkillsBench); flat depth-1 runtime calls (no recursive skill-to-skill nesting, which drops GPT-5.2 from 90% to 79% and doubles tokens, R13 SkillCraft).
Compute-first deterministic PEP 723 scripts/ adhering to the 5-point CLI contract (no TTY, --help, actionable stderr, JSON stdout, idempotent --dry-run/pagination).
Interface: Tiered Skill Router (Tier 1: deterministic stage pre-filter + L1 YAML for N ≤ 25; Tier 2: SSL bi-encoder + listwise reranker for N = 12–200; Tier 3: full-body SkillRouter for N > 200).
Layer C — Artifact & Knowledge Layer (R12, R11, R14)
Responsibility: Serves as the sole durable source of truth for all project files, schemas, canon, plans, drafts, and accepted manuscript prose.
Architectural Resolution (Cross-Report Storage Contradiction):
Tension: R12 mandates Git-tracked Markdown + disposable WAL SQLite (FTS5 + sqlite-vec); R14 proposes Neo4j Tier 1 TKG + FAISS; R11 recommends Bitemporal SQL + Contextual Hybrid RAG + optional HippoRAG 2 PPR.
Resolution: Layered Storage Abstraction. Canonical truth is ALWAYS Git-tracked plain-text Markdown/YAML/JSON (20-year durability, word-level .gitattributes diff=prose, zero vendor lock-in). The query/index engine is a pluggable derived index behind a single MCP/CLI interface:
Profile 1 (Default / Local / Single-Author, ≤200K words): Disposable .index/workspace.sqlite (WAL mode, FTS5 BM25, sqlite-vec cosine, bitemporal SQL tables, recursive staleness CTEs). Zero daemons, <200ms incremental rebuild.
Profile 2 (Scale / Multi-Book Series >200K words or Studio): Postgres + pgvector + optional Neo4j / HippoRAG 2 passage-linked PPR index for 3+ hop cross-book causal bridging (R11: 87.91% Novel evidence recall at 1,008 tok/query).
Interface: POSIX filesystem (guarded by write-locks & permissions.deny) + MCP JSON-RPC 2.0 read/query/proposal endpoints.
Layer D — Orchestration Layer (R13, R14)
Responsibility: Coordinates lifecycle phases, task decomposition, concurrency, heterogeneous model routing, durability, and rollback.
Length-Regime Adaptive Topology (Cross-Report Orchestration Resolution):
Regime 1 (<10,000 words — Short Fiction / Early Prototype): Single frontier reasoning model + progressive SKILL.md modules + isolated <1k–2k token (T ≤ 0.1, max_revisions = 2) Evaluator-Optimizer (R14: GPT-5-Reasoning 0.113 CED vs. DOME 1.033 CED).
Regime 2 (10,000–100,000+ words — Novella / Novel / Series): 5–2–3 Mediated Hybrid (R14):
5 Persistent Agents: Chief Author / Narrative Director (singleton orchestrator), Character Specialist, Continuity Auditor, Developmental Editor, Quality Assurance Agent.
2 Dynamic Roles: Story Architect (invoked at macro/act boundaries), Scene Writer (single-writer unified drafting worker).
3 Progressive-Disclosure Skills: Worldbuilding Specialist (DAG-batched pre-draft), Prose Stylist (Polish Stage 1), Line Editor (Polish Stage 2).
Bi-Phasic Coordination:
Read-Only Discovery & Pre-Draft Worldbuilding: Controlled two-board Blackboard (β → β_r) + Kahn's DAG batching (2–10 tasks/batch, ideal 6, 8–15x speedup, R14).
Coupled Prose Drafting & Canon Commits: Strictly single-writer sequential execution (D_t ⊆ completed_tasks). Lock-free CRDTs (CodeCRDT) are flatly rejected for concurrent agent prose (R14: +39.4% slowdown, +82%–189% bloat, 5%–10% semantic conflicts).
Two-Layer Durability & Recovery (R12, R14):
Local Harness (MVP): .harness/scene_queue.json, append-only progress.txt, atomic mkdir .locks/vault-write.lock, git worktree isolation (2–4 workers), and 5-step crash recovery via .harness/init.sh.
Production / Long-Running Server (Scale): Temporal Entity Workflows + LangGraph AsyncPostgresSaver (thread_id checkpointers with thin interrupt() gate nodes) + Layer 2 SagaLLM SagaCoordinatorAgent reverse compensation (C_n ... C_1 over S_A / S_O / S_D).
Layer E — Context & Memory Layer (R10, R11, R12)
Responsibility: Curates every inference turn's working context (≤32K–64K tokens) while maintaining lossless canonical truth, epistemic isolation, and 90%–95% prefix-cache economics.
4-Tier Decoupled Hybrid Memory:
Tier 0 (Working Context, ≤32K–64K tokens):
Static Top Prefix (Immutable mid-session, 90%–95% cached): Craft rubric + world_invariants.json (<1,500 tok) + Series Canon summary + POV Character Voice Package (~4K chars verbatim Style Anchor).
Dynamic Middle (≤20 chunks, target 5–10, chronologically sorted): POV-filtered Belief[char] slice (story_valid <= T_scene, tx_recorded_to IS NULL) + Key-Item Ledger S_i(t) + Contextual Hybrid RAG chunks (BM25 + Dense -> RRF k=60 -> Cross-Encoder >= 0.20 sigmoid floor).
Volatile Tail: Prior 1–2 scenes verbatim ([2, k-1] ReIO-Input / trailing 300+ words) + ephemeral intra-chapter scratchpad + current scene_spec + ~80-token user-turn identity A-anchor (R02).
Tier 1 (Episodic Archive & Contextual Hybrid RAG): Append-only verbatim books/*/raw/ chunks (250–400 tokens with situating headers [Book, Ch, Sc | POV | Location | Items], -67% failed retrievals at ~$1.02/1M tokens, ~82ms latency) + CAHM citation-anchored hierarchical summaries (source_chunk_id).
Tier 2 (Deterministic Dual-Timeline Bitemporal State & Optional PPR): Tracks Story/Valid Time (fabula), Discourse Time (syuzhet), and Transaction Time (retcon audit) across 3 Epistemic Planes (Canon_True, Belief[char_id], Syuzhet_Revealed). Activates HippoRAG 2 passage-linked PPR when corpus >200K tokens or 3+ hop causal queries dominate.
Tier 3 (Two-Speed Sleep-Time Consolidation): Drafting agent is strictly read-only toward persistent memory (R11: prevents 413-file bloat and 28% concurrent overwrite loss). Post-chapter, an async consolidator runs ADD / UPDATE / DELETE / NOOP, FactTrack pre/post-fact checks, TOKI bitemporal tombstoning, and emits .harness/proposals/ for HITL promotion.
Register-Scoped Compression Rule (R11): Never compress verbatim Style Anchors, Character Packages, or active prose tails. Restrict perplexity pruning (LLMLingua-2) strictly to secondary world lore (comp(ref_i)).
Layer F — Evaluation & Editorial Layer (R15, R16, R17, R18)
Responsibility: Enforces bounded quality hygiene, long-form continuity verification, anti-flattening telemetry, and voice-preserving multi-pass revision without circular self-grading.
Four-Tier CI/CD Governance (R15):
Tier 1 (Blocking Gates): JSON Schema validation, wiki_lint.py referential/tier integrity, permissions.deny, zero stet_lock violations, DOME/AutoWorldBuilder graph checks (CycleDetection, OneToManyConflict).
Tier 2 (Delta Regression Gates): ~10K-word terminal-window ConStory-Checker CED (≤2.5 MVP / ≤0.5 aspirational), DeCRIM atomic constraint audit (ICL-Const.+CoT, triggering revision only on ~25% flagged spans), MUSE P90 masterwork AI-pattern ceiling (23% alert rate, dialogue exempt), 7-item epistemic commitment checklist (R16: cuts drift false approval by 24–76 pp), max_churn_ratio ≤ 0.15.
Tier 3 (Non-Blocking 3-Week Trend Telemetry): Anti-Flattening Canary Floors (Thematic Motion CV drop ≤10%, Conflict beats ≥15%, Neutral narration ≤35%, StyleDistance variance ≥0.8x human), 100-Endings forecasting (no-rate < 0.45 warning), Reagan 6-arc sentiment shape, quarantined provenance telemetry (Binoculars—never a quality gate).
Tier 4 (Human Expert Escalation): Multi-hop FABLES disputes, max_revisions = 2 deadlocks, STRUCTURAL_FREEZE sign-off, Saga rollbacks, and blinded Cluster 0 vs. Cluster 1 reader panels.
Non-Sycophantic Critic Topology (R16): Specialized critics (Plot/Arc, Continuity, Voice/Line, Copy/Mechanics) never converse in peer debate (which degrades accuracy via sycophancy, R14, R16). Each runs metadata-blinded (R16: eliminates +14%–16% provenance/recency VSR) in isolated <1k–2k contexts (T ≤ 0.1) writing typed EditorialIssue objects linked to root_cause_id.
Layer G — User Interaction & HITL Oversight Layer (R12, R14, R16, R17)
Responsibility: Preserves human creative authority via Dual-Tier HITL Oversight (R14):
Tier 1 (Creative Steering): Premise forks (2–3 causally grounded options at major TPs, R01), Abstract-Act steering, Gardener vs. Architect mode toggling, and sample-scene sandboxing.
Tier 2 (Hard Approval Gates): Fires strictly at 4 irreversible boundaries: (1) Canon Bible freeze & batched chapter-end canon commits (proposals/ -> series/bible/), (2) STRUCTURAL_FREEZE & drafts/ -> raw/ promotion, (3) Saga rollback authorization (C_n ... C_1), (4) Budget caps & max_revisions = 2 deadlocks.
Layer H — Integration & Tooling Layer (R12, R13, R14)
Responsibility: Decouples universal literary infrastructure from specific agent frameworks and LLM providers.
Components:
Universal Instruction Surface: Root AGENTS.md (<200 lines) + CLAUDE.md (@AGENTS.md shim) + Hermes precedence traversal (.hermes.md > AGENTS.override.md > AGENTS.md).
Local MCP Server (2026-07-28): Wraps deterministic POSIX CLI scripts (query_bible, check_staleness, validate_schema, commit_scene_canon_delta, booknlp_pretag) identically across Hermes, Claude Code, and Codex.
LLM Gateway: OpenAI /v1-compatible router (OpenRouter for zero-ops <$3,600/mo spend; self-hosted LiteLLM at ~$200/mo above break-even, R12) enabling heterogeneous role-to-model routing (R14: Frontier Reasoning for Chief Author/Architect/Dev Editor; Frontier Creative for Scene Writer; Efficient 30B/LoRA for Character Specialists; Fast Reasoning T ≤ 0.1 for Continuity/QA).
3. Context Assembly & Post-Chapter Consolidation Data Flow
sequenceDiagram
    participant CA as Chief Author (Control-Shell)
    participant MEM as Layer E (Bitemporal SQL + Hybrid RAG)
    participant SW as Scene Writer (Read-Only to Long-Term Mem)
    participant EXT as NL-to-Format Extractor (T<=0.1)
    participant AUD as Continuity Auditor (Isolated <2k tok)
    participant HITL as Human Author (Tier 2 Gate)
    participant ART as Layer C (Git Vault + SQLite Index)

    CA->>MEM: Request Working Context (Book B, Ch C, POV P, <=32K-64K)
    MEM-->>SW: Static Prefix (90-95% Cached) + POV Belief Slice + <=10 Chrono Chunks + Tail
    SW->>SW: Unified Single-Pass Creation (<=2 Conditional references/ Sheets)
    SW->>EXT: Dual-Part Handoff (Part 0: Unconstrained Markdown Prose)
    EXT->>AUD: Part 1: Pydantic SceneDelta JSON (Source-Span Grounded)
    AUD->>ART: Run Layer 1 Checks (Schema, CycleDetection, OneToMany, P90 Lint)
    AUD->>AUD: Run Layer 2 Checks (10K CED, DOME 5-Rule, 3-Way Epistemic Classifier)
    alt Validation Fails & revisions < 2
        AUD-->>SW: Structured EditorialIssue (Tier 1 Forward-Repair)
    else Validation Fails & revisions == 2 (Cross-Chapter S_D >= 1)
        AUD->>HITL: Tier 2 Interrupt (Saga Rollback C_n..C_1 Approval)
    else Validation Passes
        AUD->>ART: Stage .harness/proposals/prop-<scene>.md
        HITL->>ART: Approve Promotion (drafts/ -> raw/, proposals/ -> series/bible/)
        ART->>MEM: Async Sleep-Time Consolidator (ADD/UPDATE/DELETE + Re-Index)
    end
4. Agent Portability & Security Boundaries
Portability Dimension
Universal Core (Repo-Tracked)
Claude Code Adapter (.claude/)
Hermes Agent Adapter (.hermes/)
OpenAI Codex Adapter (agents/)
Root Instructions
AGENTS.md (<200 lines, static)
CLAUDE.md (@AGENTS.md) + .claude/rules/
Auto-loads AGENTS.md (optional .hermes.md)
Auto-loads AGENTS.md
Procedural Skills
.agents/skills/<name>/ (6 AAIF fields)
.claude/skills/ (disable-model-invocation, context: fork)
.hermes/skill-bundles/ (requires_toolsets outside core)
agents/openai.yaml (allow_implicit_invocation: false)
Write Protection
Git pre-commit & CI hooks (Tier 0/3b read-only)
.claude/settings.json permissions.deny + PreToolUse
skills.write_approval + curator lock
Sandbox path ACLs
Tool Access
Local MCP Server + PEP 723 CLI scripts/
MCP client + allowed-tools
MCP client + terminal/file toolsets
MCP dependencies.tools
Agent Personal Memory
Never in Git (canon lives in series/bible/)
Harness-local MEMORY.md (≤200 lines)
Harness-local SOUL.md / USER.md / MEMORY.md
Harness-local session state

Supply-Chain Security Gate (R13): Because ecosystem audits found 13.4% critical vulnerabilities (ToxicSkills) and 59.5%–80.6% prompt-injection ASR (Skill-Inject), every skill bundle must pass a 3-stage CI/CD Trust Gate before activation: (1) skills-ref validate, (2) uv run scripts/*.py --help --dry-run in isolated sandbox, and (3) SHA-256 hash pinning + static prompt-injection scanning (SkillSpector).
