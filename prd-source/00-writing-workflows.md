End-to-End Writing Workflows, Autonomous Loops & HITL Governance — Novel-Harness
Document ID: NH-PRD-WF-005Version: 1.0Date: 2026-12-08Master Reference: 00-master-prd-agentic-novel-writing-harness.mdPrimary Grounding: R01, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15, R16, R17, R18
1. End-to-End 16-Phase Novel Production Lifecycle
Novel-Harness structures novel production into 16 explicit, artifact-gated phases spanning conception through final manuscript validation. Each phase defines concrete inputs, outputs, responsible role/skill, decision gates, and completion criteria. (Gardener/Discovery mode relaxes Phases 5 and 8–10 into retroactive post-draft extraction per R13 §7.4.)

#
Lifecycle Phase
Responsible Role / Skill
Primary Inputs
Primary Outputs / Artifacts
Decision Gate & Completion Criteria
1
Creative Brief & Initial Concept
Human Author + Chief Author
User seed, target word count, constraints
craft/constraints.yaml, initialized Git workspace
.harness/init.sh green; Tier 0 boundaries locked (R12)
2
Idea Exploration
Chief Author (SKL-001 Pass 1)
Raw seed, constraints.yaml
planning/premise-notes.md (3–5 VS candidates)
Tier 1 HITL: Author selects preferred dramatic seed (R01, R13)
3
Premise Development
Story Architect (SKL-001 Pass 2)
Selected seed from premise-notes.md
planning/premise-contract.json (<=1,100 tok)
validate_premise.py pass: 5-element logline, agency_alignment_pass == true (R13)
4
Genre & Audience Positioning
Story Architect (SKL-013)
premise-contract.json, target persona
craft/positioning-brief.json, tradition profile
150–170w blurb, novelty_delta non-empty, obligatory scenes mapped (R08, R17)
5
Story Architecture
Story Architect (SKL-004, SKL-014)
premise-contract.json, tradition profile
planning/beat-sheet.json, plot-graph.json, obligations.json
Acyclic Fabula DAG, TP1–TP5 scheduled, <=4 active subplots/arc (R05, R06)
6
Worldbuilding
Worldbuilding Specialist (SKL-003) + 8 Auditors
premise-contract.json, constraints.yaml
series/locked/world-invariants.json (<1,500 tok), series/bible/**
Tier 2 HITL: Canon Bible Freeze; Sanderson costs verified; CycleDetection pass (R07, R14)
7
Character Development
Character Specialist (SKL-002)
premise-contract.json, world-invariants.json
series/bible/characters/char-*.md, character-arc-ledger.json
want != need, HEXACO/CAPS valid, SymbolicThought 7-rule KG pass, Voice Anchors set (R02, R13)
8
Narrative Outline
Story Architect (SKL-004) + Dev Editor
beat-sheet.json, character-arc-ledger.json, series/bible/
Act-level DAG + obligations.json payoff windows
Upstream Dev Editor audit (max_revisions = 2); Tier 1 HITL Abstract-Act steering (R14)
9
Chapter Planning
Story Architect (SKL-004, SKL-016)
Act outline, live bitemporal state (<= book/ch)
planning/ch-XX/ch-XX-blueprint.md
CBN/CEN defined, non-repeating Hook Archetype, target word budget set (R06)
10
Scene Planning
Story Architect (SKL-004)
ch-XX-blueprint.md, 1-hop KG slice
planning/ch-XX/sc-YY.yaml (scene_spec), updated scene_queue.json
before_state != after_state, >=2/4 Necessity Gates, >=2 prepaid setup nodes for peaks (R06, R09)
11
Draft Generation
Scene Writer (SKL-005, cond. SKL-006/007, opt. SKL-017) + SKL-008
sc-YY.yaml, Tier 0 cached context (<=32K–64K), trailing 300w
drafts/ch-XX/sc-YY.md, Part 1 SceneDelta.v1, style-delta.json
check_scene_card_compliance.py (±15% words, zero withheld leaks) + <=1 P90 polish pass (R13)
12
Continuity Validation
Continuity Auditor (SKL-009)
Draft scene, SceneDelta.v1, bitemporal SQLite/TKG
canon-report.json, .harness/proposals/prop-<scene>.md
Layer 1 + 10K CED (<=2.5) + 3-Way Epistemic Gate; Tier 2 HITL batched canon commit (R10, R12)
13
Developmental Editing
Read-Only Eval (SKL-010) -> Dev Editor (SKL-011)
Completed act/manuscript, editorial-roadmap.json
Revised scenes on pass/01-dev, structural-signoff.json
Regime A (<=3 passes); all P1 must closed; Tier 2 HITL STRUCTURAL_FREEZE (R13, R16)
14
Line Editing
Line Editor (SKL-012)
structure_locked == true scenes, voice-profile.json
Bounded SEARCH/REPLACE variants on pass/03-line, style-delta.json
Regime B (<=3 passes); GATE-LINE-03 (`
15
Copyediting
Copyeditor (SKL-015)
Line-edited manuscript, craft/style-sheet.md
Copyedited scenes on pass/04-copy
0 style-sheet violations, FActScore on expository claims only, 0 stet_lock violations (R16)
16
Final Manuscript Validation
Proofreader (SKL-015) + QA Agent (SKL-010, SKL-016)
Copyedited manuscript, locked V_copyedit baseline
ReleaseManifest.v1, promoted raw/, outputs/*.{md,epub,docx,pdf}
Zero unrequested rewrites, MVES pass, 5-dim QA rubric; Tier 2 HITL Final Release Gate (R14, R16)
2. Autonomous Writing & Revision Loops
2.1 Inner Per-Scene Writing & Continuity Loop (Phases 9–12)
Every scene executes a bounded, crash-recoverable loop (R11, R12, R13, R14):

Plan Before Writing: Hydrate sc-YY.yaml strictly AFTER scene_{N-1} commits to prevent cascading chapter drift (R06). Assemble Tier 0 working context (<=32K–64K tokens) keeping static canon + POV Style Anchor in the top cached prefix (90%–95% discount) and POV-filtered Belief[POV] + 5–10 chronologically sorted chunks in the dynamic middle (R11).
Execute Single-Pass Writing: Scene Writer (SKL-005) drafts unconstrained Markdown (Part 0) with <=2 conditional references/ sheets (SKL-006/SKL-007) and appends scene-to-scene deltas to the ephemeral intra-chapter scratchpad (strictly read-only toward persistent memory, R11). Optionally runs <=1 P90-calibrated SKL-008 polish pass.
Extract & Review (Isolated Context): A T <= 0.1 NL-to-Format extractor emits source-span-grounded SceneDelta.v1 (Part 1). An isolated Continuity Auditor (<1k–2k tok, T <= 0.1) runs Layer 1 deterministic checks (<=3 retries for schema/graph syntax), entropy/entity-hub triggers, and ConStory-Checker + DOME 5-rule verification (R14).
Detect Problems & Bounded Repair (max_revisions = 2):
Local / Uncommitted Fault (S_D out-degree = 0): Emit typed EditorialIssue for Tier 1 Forward-Repair by Scene Writer (capped at max_revisions = 2).
Cross-Chapter / Committed Fault (S_D out-degree >= 1 or revisions == 2 deadlock): Trigger Tier 2 HITL Interrupt before SagaCoordinatorAgent executes reverse compensation (C_n ... C_1) and DHO re-expansion (R14).
Apply Approved Changes & Update Memory (Two-Speed Consolidation): Once a chapter passes audit and Tier 2 HITL approves .harness/proposals/ and drafts/ -> raw/ promotion, the asynchronous Sleep-Time Consolidator executes ADD/UPDATE/DELETE/NOOP, FactTrack invariant checks, CAHM summary merging, Contextual Hybrid RAG indexing, and incremental SQLite rebuild (R11, R12).

stateDiagram-v2
    [*] --> ScenePlanning: Select Next Item (scene_queue.json)
    ScenePlanning --> ContextHydration: sc-YY.yaml Validated
    ContextHydration --> UnifiedDrafting: Tier 0 <=32K-64K (90-95% Cached)
    UnifiedDrafting --> ProsePolish: Part 0 MD + Part 1 SceneDelta
    ProsePolish --> ContinuityAudit: <=1 P90 Pass (pathological == 0)

    state ContinuityAudit {
        [*] --> Layer1Deterministic: Schema, CycleDetection, OneToMany (<=3 retries)
        Layer1Deterministic --> Layer2Semantic: Pass
        Layer2Semantic --> Epistemic3Way: 10K CED + DOME 5-Rule
    }

    ContinuityAudit --> Tier1ForwardRepair: Fail & rev < 2 (S_D == 0)
    Tier1ForwardRepair --> UnifiedDrafting: Targeted EditorialIssue
    ContinuityAudit --> Tier2SagaInterrupt: rev == 2 OR Cross-Chapter S_D >= 1
    Tier2SagaInterrupt --> SagaRollback: HITL Approves C_n..C_1
    SagaRollback --> ScenePlanning: DHO Re-Expand
    ContinuityAudit --> ProposalStaging: Audit Pass
    ProposalStaging --> AsyncConsolidation: Tier 2 HITL Approves Batch
    AsyncConsolidation --> [*]: Commit Bitemporal + Re-Index SQLite
2.2 Macro Two-Regime Editorial Loop (Phases 13–16)
To prevent simultaneous macro/micro interference and endless overediting (R16 §6.1–6.3):

Regime A (Cyclic Macro & Scene Loop, <=3 passes): Read-only metadata-blinded critics (SKL-010) emit root-cause-linked EditorialIssues (suppressing LOCs on structurally broken scenes, R16). SKL-011 proposes AST macro operations (MOVE_SCENE, MERGE_SCENES, DELETE_SCENE) on Git branch pass/01-dev, verified against decision_log.jsonl (blocking A -> B -> A oscillation).
One-Way STRUCTURAL_FREEZE Gate: When all P1 must issues close and HITL signs off, structural-signoff.json locks scene order and SHA-256 hashes.
Regime B (Sequential Micro Passes, <=3 passes/layer): Line Editing (pass/03-line) -> Copyediting (pass/04-copy) -> Proofreading (pass/05-proof). Every edit proposes 2–3 bounded SEARCH/REPLACE variants gated by GATE-LINE-03 (|d| <= 0.5, max_churn_ratio <= 0.15, 7-item commitment checklist) and halts when normalized edit distance & word-count delta < epsilon ([0.02, 0.03]). Any severe causal impossibility discovered in Regime B emits developmental-escalation.json rather than applying a broken local patch.
3. Multi-Agent Collaboration: Comparative Analysis & Recommendation
Synthesizing R13 (MUSE, SkillsBench, Kim et al.) and R14 (MAGNET, ConStory-Bench, MAST, AutoWorldBuilder, CodeCRDT), five orchestration architectures were evaluated:

Architecture
Strengths
Empirical Failure Modes / Costs
Optimal Fit
1. Single Agent + Specialized Skills
Zero handoff loss; lowest CED below 10K words (R14: GPT-5-Reasoning 0.113 CED vs. DOME 1.033).
Linear error growth (r = 0.973), self-validation collapse (42% pass), rubric decay (76.8 -> 71.0 at 100p).
Short fiction (<10,000 words) & MVP single-chapter prototyping.
2. Multiple Specialized Peer Agents (Swarm / Debate)
High parallel exploration; broad brainstorming.
41%–86.7% MAST failure rates; 17.2x error amplification (R13); sycophancy degrades debate below single voting (73.92% vs. 77.75%, R14/R16); 10x CED when splitting prose (R13).
Rejected for drafting, canon, and editorial critique.
3. Strict Hierarchical / Linear SOP
Cuts FC1/FC2 failures by 60%–68% (R14 MetaGPT); maximizes multi-hop memory (22.27 F1).
1.56x more FC3 verification failures without cyclic gates; weak retrieval (11.76% GAIA); rigid outlines decouple plot from character state (R14).
Backbone only (must add cyclic verification + read-only discovery).
4. Dynamic Agent Delegation / Lock-Free CRDT
8–15x speedup on decoupled DAG tasks; 0% syntactic conflicts on Yjs.
5%–10% semantic conflicts, +39.4% slowdown, +82%–189% bloat on coupled prose (R14 CodeCRDT); thrashing above N > 10.
Decoupled pre-draft DAGs only; flatly rejected for coupled prose.
5. Length-Regime Adaptive 5–2–3 Mediated Hybrid (RECOMMENDED)
Combines single-agent simplicity <10K words with centralized state, single-writer unified prose, isolated critics (-57%–59.6% annotations at 20–100p, R14), and heterogeneous routing (~$30/100p baseline).
Higher initial engineering complexity (state machine + MCP + SQLite/TKG).
Committed Production Architecture for 10K–500K+ word novels.
Committed Recommendation (R13, R14)
Adopt a Length-Regime Adaptive 5–2–3 Mediated Hybrid:

Below 10,000 words: Single Frontier Reasoning Agent + SKILL.md + isolated <1k–2k token (T <= 0.1, max_revisions = 2) Evaluator-Optimizer.
10,000–500,000+ words:
5 Persistent Agents: Chief Author (control-shell, stall k >= 15 & domain-shift t mod 40 = 0 timers), Character Specialist (30B/LoRA, T = 0.2–0.4), Continuity Auditor (T <= 0.1, <2k tok, TKG commit-lock), Developmental Editor (T = 0.2, annotation-log lock), QA Agent (T <= 0.1, final release gate).
2 Dynamic Roles: Story Architect (macro/act boundaries), Scene Writer (single-writer unified prose drafting, Frontier Creative T = 0.35–0.5).
3 Progressive-Disclosure Skills: Worldbuilding Specialist (Kahn's DAG batch 2–10, ideal 6), Prose Stylist (<=1 P90 pass), Line Editor (minimal SEARCH/REPLACE pass).
Non-Sycophantic Critics: Critics never debate; they write independent, metadata-blinded EditorialIssue artifacts adjudicated by deterministic gates and collaborative belief refinement (Size <= 7, KS D_t < 0.05) reserved strictly for high-stakes milestone/ending selection (R14).
4. Human-in-the-Loop (HITL) Design
Empirical Dramatron studies (R14 §6.3) prove step-by-step micromanagement causes >50% low author ownership and pruning fatigue, whereas interactive steering at creative forks achieves 77% enjoyment and 92% creative surprise. Novel-Harness therefore partitions human intervention into three strict bands:

Intervention Band
Specific Touchpoints
Mechanism
Rationale
Required (Tier 2 Hard Interrupts)
(1) Canon Bible Freeze (Phase 6); (2) Batched Chapter-End Canon Commits (proposals/ -> series/bible/); (3) Draft Promotion (drafts/ -> raw/) & STRUCTURAL_FREEZE; (4) Saga Rollback (C_n ... C_1); (5) Budget caps, max_revisions = 2 deadlocks, Final Release Gate
Typed interrupt() / Approval Signals with approve | edit | reject | respond (R14)
Preserves human creative authority over irreversible canon, structure, and cost (R12, R14, R16).
Optional (Tier 1 Creative Steering)
Premise selection (2–3 causally grounded forks, R01); Abstract-Act & midpoint direction; Gardener vs. Architect toggle; stet locks on specific spans; Sample-scene sandboxing of contested edits (R16); Slow-track literary metric overrides (R17)
Non-blocking dashboard controls, locked: true beat flags, and stet_lock: true span tags
High creative leverage without interrupting autonomous multi-scene drafting flow.
Unnecessary (Fully Autonomous)
Layer 1 schema/frontmatter linting; SQLite WAL incremental re-indexing; <=3 deterministic schema/graph syntax retries; P90 pathological filter-verb cleanup (SKL-008); Intra-chapter scratchpad tracking; Silent mechanical typo fixes in Copyediting (thegrey -> the grey)
Automated deterministic scripts/ and bounded agent loops
Zero creative ambiguity; automating removes toil without risking authorial voice.

