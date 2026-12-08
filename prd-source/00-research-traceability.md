Research Traceability Matrix, Contradiction Ledger & Evidence Audit — Novel-Harness
Document ID: NH-PRD-TRACE-008Version: 1.0Date: 2026-12-08Master Reference: 00-master-prd-agentic-novel-writing-harness.mdCorpus Audited: 18/18 Research Reports (R01–R18, 164,246 words) in My drive/0 - PENELITIAN/Novel-harness/ — 0 missing, 0 inaccessible, 0 unread.
1. Source Corpus Completeness & Evidence Audit (R01–R18)
ID
Domain
Source Filename
Words
Evidence Composition
Key Quantitative Anchors
R01
A
01-science-of-exceptional-fiction.md
7,689
High Empirical (Meta-analyses, fMRI, stylometry, AI benchmarks) + Narratology
van Laer ($N>20K$); Maisto $r=0.5237$; Tian TP4/TP5 suppression; Remember Me KG $0.689$ vs $0.622$
R02
A
02-character-psychology-and-engineering.md
5,464
High Empirical (ESM mega-analyses, HEXACO, RPLA benchmarks) + Craft
Fleeson $49\text{–}78%$ within-person var; HEXACO $R=.81$ Dark Triad; ContextEcho ~80-tok A-anchor; SymbolicThought 7 rules
R03
A
03-prose-craft-and-literary-voice.md
8,809
High Empirical (DLT, StyleRemix, ConWriter, Slop) + Stylistics
DLT $r^2=0.59$; StyleRemix <=4 axes (5+ drops -16% grammar); ConWriter -50.6% to -87.5% CED; Slop judge $\kappa\approx0.0$
R04
A
04-dialogue-and-subtext-engineering.md
7,297
High Empirical (Corpus CA, ECP, HER RL, CoSER) + Pragmatics
ECP echoing 82% -> 0%; HER phrase templates 75.14% -> 2.5%; BNC disfluency ~6,500/M; CoSER 59.06 -> 62.63
R05
B
05-story-architecture-and-plot-engineering.md
5,485
High Empirical (Causal recall, TRIPOD, FlawedFictions, Nonlinear) + Craft
Causal chain 0% recall loss vs ~50% dead-end; Nonlinear LLM $\tau=+0.97$ vs G2 0/48 leaks (72% pref); <=4 subplots
R06
B
06-scene-engineering-and-pacing.md
7,131
High Empirical (100-Endings, DOME, CONCOCT, Event-Indexing) + Craft
100-Endings LLM 0.215 vs New Yorker 0.607 (Thick Beats 0.139 -> 0.339); Agents' Room 3x trigram rep; DOME -87.61% CR
R07
B
07-worldbuilding-and-fictional-universes.md
7,332
Mixed (Cognitive narratology, historical sociology, IEEE survey, NarraWorld)
Xu et al. 15.7%–22.9% LLM self-contradiction; Sanderson 3 Laws; Ryan Minimal Departure; 4-projection graph
R08
B
08-genre-intelligence-and-conventions.md
11,133
High Empirical (ConStory-Bench, Storyteller, MUSE, Trope stats) + Genre Theory
Tutone $5.00\pm0.00$ ceiling ($\tau_b=0.01$ Surprise); ~70/30 hybrid spine + 100% contract; Gate 1 CED <=0.5
R09
C
09-emotional-architecture-and-reader-psychology.md
5,997
High Empirical (fMRI, ADT, ETIM, NES, kama muta $N=3,542$) + Theory
ADT 63% enjoyment var; Excitation transfer ~2–5 min; kama muta $r=0.54$; Reagan 6 arcs; >=2 setup nodes
R10
C
10-long-form-narrative-continuity.md
9,254
Very High Empirical (NarrativeWorldBench, ConStory, FABLES, STALE, PACMI)
ConStory $r=0.478\text{–}0.973$; Mid-book trough 40–60%; Picture CoT leaks 18% -> 2%; SCORE 0% -> 98% item; PACMI 0.99
R11
C
11-narrative-memory-and-context-engineering.md
8,405
Very High Empirical (RULER, NoLiMa, TLDM, NovelQA, NoCha, RECON, GraphRAG-Bench)
32K–64K effective ceiling; Contextual Hybrid RAG -67% fail (~82ms); HippoRAG 2 87.91% recall; Graphiti 0/64 irony; 90–95% cache
R12
D
12-artifact-based-workspace-architecture.md
6,593
High Production + Empirical (FSAgent/MemAgent, LongMemEval-S, Anthropic, Mintlify)
Pure grep 29.7% vs SQL+vec 87.1%; SQLite FTS5 0.953 hit@5; OpenRouter vs LiteLLM ~$3,600/mo break-even
R13
D
13-agentic-literary-skills-engineering.md
10,386
Very High Empirical (SkillsBench, SkillCraft, MUSE, Kim et al., Skill++, Security)
SkillsBench +16.6 pp (<=3 skills); SkillCraft nesting 90% -> 79%; MUSE P90 23% vs 96% naive; ToxicSkills 13.4%
R14
D
14-multi-agent-novel-orchestration.md
9,607
Very High Empirical (MAGNET, MAST 1,642 traces, AutoWorldBuilder, CodeCRDT, SagaLLM)
MAGNET -57%–59.6% annotations (~$30/100p); MAST 41–86.7% fail; Kahn DAG 8–15x; CodeCRDT 5–10% semantic conflict
R15
E
15-literary-evaluation-and-quality-assurance.md
29,131
Very High Empirical (32 studies: HANNA, TTCW, WPB, LitBench, CrEval, Flattening)
DPO/RLVR -91% style var, -22.2% thematic CV; Cluster 0 vs 1 bifurcation; WPB zero-shot 53.9% vs RM-R1 81.8%
R16
E
16-editorial-intelligence-and-revision.md
9,853
High Empirical (Voice Under Revision, Semantic Audit, Aider, Textual Relaxation) + Standards
Voice prompts fail 100% (`
R17
F
17-commercial-fiction-and-bestseller-intelligence.md
7,265
High Econometric + Telemetry (BookScan 170K, Jellybooks, CoverRater, WWM)
Kurtosis 443–619; <1% base rate (<4% precision); Cover <1.7s (+37% CTR); Blurb 150–170w; Email 40x income gap
R18
F
18-reader-experience-and-retention-engineering.md
7,415
High Empirical (SWAS, NEM, Wirz cliffhanger, Webtoon Cox survival, NCPM)
Jellybooks >75% top 5%; RR ~24% Ch1→2 drop; Wirz cliffhangers boost arousal, not delayed return; NFCC thread trust
2. Cross-Report Contradiction Resolution Ledger
#
Contradiction / Competing Approaches
Supporting Reports
Evidence Assessment
Context-Dependence & Committed PRD Resolution
C1
Storage Backend: Git-tracked Markdown + disposable WAL SQLite (R12) vs. Neo4j TKG + FAISS (R14) vs. Bitemporal SQL + HippoRAG 2 PPR (R11)
R11, R12, R14
Strong empirical benchmarks for all three in different scale regimes (R12 SQLite 0.953 hit@5; R11 HippoRAG 2 87.91% recall; R14 Neo4j+FAISS 89.9% compression).
Scale-dependent. Resolution: Layered Storage Abstraction (FR-020, FR-032). Canonical truth is ALWAYS Git-tracked Markdown/YAML/JSON. Default Local/MVP (<=200K words) uses disposable WAL SQLite (FTS5 + sqlite-vec + bitemporal SQL). Optional Scale Backend (>200K multi-book/studio) plugs in Postgres+pgvector / Neo4j + HippoRAG 2 PPR behind identical MCP interfaces.
C2
Single-Agent + Skills vs. Multi-Agent Teams: Naive multi-stage prose splitting degrades quality (R13 MUSE: 10x CED, Agents' Room 72.51 vs zero-shot 86.79) vs. Multi-agent MAGNET cutting 100p errors -57%–59.6% (R14)
R13, R14
High empirical consistency once length and coupling are controlled.
Length & coupling-dependent. Resolution: Length-Regime Adaptive 5–2–3 Hybrid (FR-033, FR-014). <10K words = Single Frontier Agent + SKILL.md + isolated verifier. >=10K words = 5 persistent state/audit agents + 2 dynamic roles + 3 skills, strictly enforcing Single-Writer Unified Scene Drafting (never splitting one scene across sequential prose agents).
C3
Revision Pass Caps: <=1 polish/edit round (R13) vs. max_revisions = 2 (R14) vs. <=3 passes/regime with $\epsilon \in [0.02, 0.03]$ (R16)
R13, R14, R16
R13 cites single-scene polish decay; R14 cites AutoWorldBuilder/StoryVerse deadlocks; R16 cites Self-Refine plateau (2–3) and Wu et al. textual relaxation.
Scope-dependent. Resolution: Tiered Pass Bounds (FR-038, FR-044, FR-045). <=1 automated post-draft polish pass (SKL-008); max_revisions = 2 for automated inner continuity/critic loops (<=3 deterministic schema syntax retries); <=3 bounded macro-editorial passes per regime in Regime A/B halting early when normalized edit delta < epsilon ([0.02, 0.03]).
C4
LLM-as-a-Judge vs. Deterministic & Trained Verifiers: Zero-shot LLM judges fail TTCW ($\kappa \le 0.035$), Slop ($\kappa \approx 0.0$), and WPB (53.9%) (R03, R08, R15, R16) vs. WritingBench (87%) and RM-R1/CrEval/LitBench (78–81.8%) (R15)
R01, R03, R08, R15, R16
Very strong empirical evidence across >15 benchmarks.
Construct & training-dependent. Resolution: Four-Tier Governance (FR-041–FR-047). Ban holistic 1–5 Likert zero-shot LLM judges. Use zero-LLM deterministic checks for Tier 1–2 hygiene, isolated metadata-blinded atomic checklists (ICL-Const.+CoT, 7-item commitment) for factual/epistemic checks, epistemology-indexed trained RMs (advisory) for preference, and human panels for Tier 3–4 literary merit.
C5
Outlining (Architect) vs. Discovery (Gardener): Rigid pre-outlining inhibits discovery (R01 Galbraith) and breaks non-Western grammars (R13 Fabula) vs. Thick beat plans doubling late-stage tension (R06 100-Endings 0.139 -> 0.339)
R01, R05, R06, R13, R16
Strong empirical evidence on both sides.
Author-mode & genre-dependent. Resolution: Dual-Mode Pipelines (FR-004, FR-040). Support Architect (hard scene_spec + multi-tradition profiles) and Gardener (premise/world-cost seed + retroactive KG extraction + mid-novel pivot to Architect). Never force Save the Cat onto kishotenketsu.
C6
Commercial Convention vs. Literary Originality: Surface readability drives reach (R17 $r=-0.25$) vs. syntactic complexity/unpredictability driving prizes & Cluster 1 experts (R15, R17)
R01, R08, R15, R17
High empirical rigor (Chicago Corpus 9,089 novels, Marco et al. $k=2$ clusters, Feldkamp).
Layer & persona-dependent. Resolution: Layer Separation & Epistemology Routing (FR-007, FR-008, FR-047). Enforce genre conventions strictly in Stage 1 packaging (cover/blurb/BISAC) and Stage 2 cognitive hygiene, while preserving originality in premise/voice (novelty_delta) and parameterizing evaluation by Cluster 0 vs. Cluster 1 persona.
C7
Voice-Preserving Prompts vs. RLHF Normalization: Editorial guidelines advise preserving voice (R16 CIEP), but voice-preserving prompts fail across 100% of 39 marker-model pairs (R16 Voice Under Revision)
R03, R15, R16
Very strong empirical proof (`
d
C8
Chapter-End Cliffhangers vs. Long-Term Retention: Craft folklore mandates cliffhangers every chapter vs. Wirz et al. ($N=133$, R18) proving cliffhangers boost acute arousal but NOT delayed multi-day return
R06, R18
Controlled randomized lab experiment + serial telemetry.
Session-horizon dependent. Resolution: Balanced Hook Rotation (FR-016 / SKL-016). Rotate 5 Non-Artificial Hook Archetypes with zero consecutive repeats, pairing local erotetic micro-closure (satisfying delayed return) with a forward macro-curiosity question (driving binge continuation).
3. Master Research-to-Requirement Traceability Matrix
Product Decision / Subsystem
Functional / Non-Functional IDs
Source Modules
Supporting Evidence / Finding
Evidence Strength
Confidence
Implementation Implication
Git Markdown Truth + Disposable WAL SQLite
FR-017–FR-021, NFR-008
R12 §3, §5
Pure grep 29.7% vs SQL+vec 87.1%; SQLite FTS5 0.953 hit@5; Markdown 20-yr durability
High (Empirical)
High
System Architecture + Storage Layer
Four-Tier Stratified Authority & HITL Proposals
FR-019, FR-022, FR-050, NFR-006
R12 §6.2, §7.1; R14 §6.3
CLAUDE.md advisory only; Dramatron >50% low ownership on micromanagement vs 77% enjoyment on steering
High (Prod + Emp)
High
Dual-boundary ACLs + .harness/proposals/
Bounded Tier 0 Context (<=32K–64K) + 90–95% Prefix Cache
FR-027, NFR-002, NFR-011
R11 §1.2–1.3, §2.1; R02 §8
NoLiMa (11/13 <50% at 32K), TLDM (0/7 >64K), ContextEcho ~80-tok A-anchor
Very High (8 Benchmarks)
Very High
Context Assembler + Static Top-Prefix
Two-Stage Contextual Hybrid RAG + Optional HippoRAG 2 PPR
FR-028, FR-032, NFR-003
R11 §3.3, §4.1–4.3
Contextual Retrieval -67% fail (~82ms); GraphRAG -34% entity drop & 377x query cost; HippoRAG 2 87.91% recall
Very High (Empirical)
High
Default Hybrid RAG + Pluggable Scale PPR
Dual-Timeline Bitemporal 3-Plane Epistemic State
FR-025, FR-026, FR-029
R10 §2–4; R11 §4.3; R13 §5.1
Graphiti 0/64 irony (0.574 vs NWM 0.898); SCORE 0%->98% items; PACMI 0.99 multi-hop; destructive update 1.00->0.42
Very High (Empirical)
Very High
Bitemporal SQL/TKG + Belief[POV] Hard Filter
Two-Speed Async Post-Chapter Consolidation
FR-030, NFR-001
R11 §5.1–5.2
Inline writes cause 413-file bloat & 28% concurrent loss; sleep-time ~5x less test compute & +13–18% stateful accuracy
High (Empirical)
High
Read-only Drafter + Async Consolidator
Register-Scoped Lossless Compression
FR-031
R11 §3.1–3.2
Omitting ~4K Voice Anchor drops Character Design 6–8.6 pts & raises AIGC 34.7%->44.6%
High (Empirical)
High
Protect Style Anchors; LLMLingua-2 lore-only
AAIF 6-Field Portable Core + <=3 Skills + Depth-1
FR-009–FR-013, FR-055, NFR-004
R12 §9.2; R13 §1–3, §7
SkillsBench +16.6 pp (<=3); SkillCraft nesting 90%->79%; Skill++ +23.1 pp; ToxicSkills 13.4%
Very High (Empirical)
Very High
.agents/skills/ + Thin Adapters + Trust Gate
Unified Single-Pass Scene Writing (SKL-005)
FR-014, FR-037
R06 §6.5; R13 §5.1; R14 §3.3
Multi-stage prose splitting causes 10x CED (10.52–13.41 vs 0.520); inline JSON degrades reasoning (Tam et al.)
High (Empirical)
High
Single-Writer Part 0 MD + Part 1 Extractor
Length-Regime Adaptive 5–2–3 Orchestrator + Heterogeneous Routing
FR-033–FR-036, NFR-011
R14 §1–4, §7.3
<10K GPT-5 0.113 CED vs DOME 1.033; 20–100p MAGNET -57%–59.6% annotations at ~$30/100p; Kahn DAG 8–15x
High (Empirical)
High
Adaptive Control-Shell + Role-Model Router
Checkpoint-Replay + Saga Compensatory Rollback
FR-038, FR-039, NFR-010
R14 §5.3, §6.2
MAST 41–86.7% failure; max_revisions=2 circuit breaker; Temporal/LangGraph + SagaLLM C_n..C_1
High (Emp + Prod)
High
Two-Layer Durability & Recovery
Character Psych Engine (HEXACO/CAPS) + SymbolicThought KG
FR-002, FR-003
R02 §1, §7–8; R13 §4.2
Within-person var 49–78%; HEXACO $R=.81$; SymbolicThought >25% over human recall
High (Empirical)
High
char-<slug>.md schema + validate_kg.py
Prose Craft (<=4 Style Axes), Dialogue ECP & Emotional Appraisal
FR-001, FR-005, FR-006, FR-060
R01, R03, R04, R09
StyleRemix 5+ axes -16% grammar; ECP echoing 82%->0%; ADT 63% var; >=2 prepaid setups; CoMPASS boundary
High (Empirical)
High
voice-profile.json, appraisal_vector, SKL-006/007
Multi-Tradition Plot DAG, Nonlinear Syuzhet & Scene Necessity
FR-004, FR-040, SKL-014
R05, R06, R08, R13
Causal 0% recall loss; Nonlinear G2 0/48 leaks (72% pref); Thick Beats 0.139->0.339; Fabula non-Western support
High (Empirical)
High
plot-graph.json, scene_spec, Gardener pivot
Masterwork P90 Linter, 10K CED & Blinded Critics (DeCRIM)
FR-041–FR-043
R10, R13, R15, R16
MUSE P90 23% vs 96%; 10K terminal window 99.2% recall; Silent Judge +14–16% VSR; DeCRIM -57% cost
Very High (Empirical)
Very High
Layer 1/2 Evaluation & Critic Pipeline
Two-Regime Editorial (STRUCTURAL_FREEZE), SEARCH/REPLACE & GATE-LINE-03
FR-044, FR-045, FR-048
R13 §6.1; R16 §4–6
Voice prompts fail 100%; 7-item checklist -24 to -76 pp drift; Aider diffs 20%->61%; Wu et al. $\epsilon\in[0.02,0.03]$
High (Emp + Craft)
High (Provisional on 0.15 churn)
Branch-per-pass Git + Surgical Proposals
Anti-Flattening Canary & Epistemology-Indexed Verifiers
FR-046, FR-047, NFR-009
R06, R15 §1, §7.5, R18
DPO/RLVR -91% style var & -22.2% thematic CV; Cluster 0 vs 1 bifurcation; WPB RM-R1 81.8% vs 53.9% zero-shot
High (Empirical)
Medium-High (Canary Hypothesis)
Non-blocking Trend Telemetry + Cluster Routing
Commercial Positioning, Retention & Anti-Bestseller-Score Rule
FR-007, FR-008, SKL-016
R08, R17, R18
Kurtosis 443–619; <4% precision on <1% base rate; Cover +37% CTR; Blurb 150–170w; Wirz cliffhanger paradox
High (Econometric + Exp)
High
positioning-brief.json + Retention Auditor
4. Scientific Evidence vs. Expert Opinion vs. Product Hypotheses
Scientifically Supported (Empirical Benchmarks, Meta-Analyses, Controlled Experiments): 32K–64K effective context ceiling (R11), linear continuity decay & mid-book trough (R10), RLHF narrative flattening (-91% style variance, R15), voice-preserving prompt failure (|d|=0.60–1.45, R16), zero-shot LLM judge failure on TTCW/Slop/WPB (R03/R15), multi-agent coordination failure rates (41–86.7%, R14), base-rate collapse of bestseller classifiers (<4% precision, R17), cliffhanger paradox (R18), and 7-item epistemic commitment checklist gains (-24 to -76 pp drift, R16).
Practitioner Consensus / Publishing Industry Standards: US EFA / UK CIEP / Editors Canada macro-to-micro pass ordering and stet authority (R16), Sanderson's Three Laws (R07), Swain Scene/Sequel & Coyne 12 Content Genres (R06/R08), 4-layer 150–170w blurb & cover fluency benchmarks (R17), Six-Part Series Bible (R05/R12).
Explicit Product Hypotheses (Requiring Prototyping / Validation): Anti-Flattening Canary exact threshold floors (R15 §7.5), BookNLP + pov_character_id FID routing (R13), max_churn_ratio = 0.15 (R16 §6.3), epsilon in [0.02, 0.03] transfer from abstracts to fiction (R16 §5.3), 100-Endings novel-scale checkpointing (R06/R08), and KPI targets such as >=65% proposal acceptance rate and <10% deadlock rate.
5. Identified Research Gaps Across the 18-Report Corpus
Cross-Lingual & Non-Western Calibration (R01, R06, R15): Stylometric baselines, P90 AI-pattern thresholds, and anti-flattening metrics are predominantly English/Western-calibrated.
Long-Form Novel Revision Benchmarks (R16): No public benchmark evaluates full 80K–100K-word multi-subplot developmental revision end-to-end.
Multi-Hop Faithfulness Ceiling (R10, R15): Full-book automated claim verifiers still cap at 0.582 Unfaithful F1 with 75% false positives on indirect inference (FABLES), and RECON shows non-Oracle cascading retcon reasoning caps at 22.4%.
Automated Level-3 Narrative Identity Arcs (R02): Evaluating multi-chapter psychological arc coherence remains an open frontier requiring human editorial judgment.
Contextual Hybrid RAG vs. HippoRAG 2 NovelQA Parity (R11): Head-to-head comparison at equalized token budgets on NovelQA has not yet been published.
Direct MAGNET vs. Frontier Reasoning 100K-Word Comparison (R14): ConStory-Bench tested GPT-5-Reasoning at 8K–10K words while MAGNET tested Claude Opus 4.7 at 20–100 pages; direct 100K-word head-to-head telemetry remains an open benchmark gap.
6. Consolidated Source Bibliography (Primary Research Modules)
Domain A (Authorial Intelligence & Craft): R01 Science and Theory of Exceptional Fiction Writing; R02 Character Psychology and Engineering; R03 Prose Engineering: Literary Style, Authorial Voice, Sentence Craft, and Advanced Fiction Writing Techniques; R04 Dialogue Engineering: Natural Conversation, Character Voice, Subtext, Conflict, and Interpersonal Dynamics in Fiction.
Domain B (Story & Narrative Engineering): R05 Story Architecture and Plot Engineering; R06 Scene Engineering and Pacing; R07 Worldbuilding Engineering: Fictional Worlds, Social Systems, History, Geography, Culture, and Internal Consistency; R08 Genre Engineering: Genre Conventions, Reader Expectations, Narrative Tropes, and Genre Innovation.
Domain C (Long-Form Novel Engineering): R09 Emotional Architecture and Reader Psychology; R10 Long-Form Narrative Continuity; R11 Narrative Memory Engineering: Long-Term Memory, Context Management, Retrieval, and Information Compression for Autonomous Novel Writing Agents.
Domain D (Agentic Skills & Workspace): R12 Artifact-Based Agentic Workspace Architecture; R13 Agentic Literary Skills Engineering; R14 Multi-Agent Novel Orchestration.
Domain E (Evaluation & Optimization): R15 Literary Evaluation Engineering; R16 Editorial Intelligence and Revision.
Domain F (Publishing & Commercial Intelligence): R17 Commercial Fiction Intelligence; R18 Reader Experience Engineering.
