Implementation Roadmap, MVP & Engineering Backlog — Novel-Harness
Document ID: NH-PRD-ROAD-007Version: 1.0Date: 2026-12-08Master Reference: 00-master-prd-agentic-novel-writing-harness.mdPrimary Grounding: R11, R12, R13, R14, R15, R16, R17, R18
1. MVP Definition (Phase 1 Vertical Slice)
The MVP is the smallest end-to-end literary production harness that demonstrates the full artifact-first novel lifecycle (conception → architecture → drafting → continuity → editorial → export) on a single 50,000–100,000-word novel, operating locally across Hermes Agent and Claude Code with zero proprietary database infrastructure.

Included in MVP (P0 Essential)
Deferred Post-MVP (P1–P3 Enhancements)
Canonical Git novel-workspace/ + Draft 2020-12 JSON Schemas + .harness/init.sh (FR-017–FR-019, FR-024)
Web Workspace Dashboard, Visual Plot DAG & Timeline UI (FR-049 Web, FR-051–FR-054)
Disposable WAL SQLite index (FTS5 + sqlite-vec + bitemporal 3-plane state + staleness CTEs) (FR-020–FR-021, FR-025–FR-026)
Scale Backend: Postgres+pgvector / Neo4j + HippoRAG 2 PPR for >200K multi-book series (FR-032)
Bounded Tier 0 Context Assembler (<=32K–64K, 90–95% prefix cache) + Two-Stage Hybrid RAG + Async Consolidator (FR-027–FR-030)
Persistent BookNLP MCP daemon (MVP uses lightweight regex/NER + pov_character_id pre-tagger) (FR-057)
12 Core Portable Skills (SKL-001–SKL-012) passing skills-ref validate + local MCP server + .claude/ & .hermes/ adapters (FR-009–FR-012, FR-014, FR-055–FR-056)
Optional/Advanced Skills: SKL-013–SKL-018 (Commercial Positioning, Nonlinear Syuzhet, Writers' Room Ensemble, Series Retcon) (FR-007–FR-008, FR-015)
Single-agent <10K / deterministic Macro-SOP + heterogeneous routing + max_revisions = 2 + Dual-Part A2A handoff (FR-034, FR-036–FR-038)
Full Temporal Entity Workflow + LangGraph AsyncPostgresSaver + SagaLLM C_n..C_1 server (FR-033, FR-035, FR-039)
Layer 1 Immune System, P90 AI-Pattern Linter, 10K CED Auditor, Metadata-Blinded Critics, STRUCTURAL_FREEZE, GATE-LINE-03, CLI HITL Review Queue (FR-041–FR-045, FR-048, FR-050)
Epistemology-indexed trained RMs (LitBench / RM-R1 / CrEval-14B), 100-Endings canary dashboard, EPUB/PDF export (FR-046–FR-047, FR-058)
2. Four-Phase Development Roadmap
Phase 1: MVP — Artifact Workspace, Core Skills & End-to-End Local Harness (Weeks 1–8)
Objectives: Ship a rock-solid local CLI + MCP harness running identically on Hermes Agent and Claude Code, proving an end-to-end 50K+ word novel run with bounded continuity errors and voice-preserving surgical edits.
Key Deliverables: novel-harness CLI (init, lint, index, review, promote), .schemas/ Draft 2020-12 pack, WAL SQLite index, Local MCP Server, SKL-001–SKL-012, .claude/ & .hermes/ adapters, Layer 1 & Layer 2 QA gates, Tier 2 CLI HITL approval queue.
Included Features: All 29 P0 functional requirements (FR-001, FR-002, FR-004, FR-009–FR-012, FR-014, FR-017–FR-022, FR-024–FR-030, FR-034, FR-036–FR-038, FR-041–FR-045, FR-048, FR-049 CLI, FR-050, FR-055, FR-056).
Dependencies: Node/ESLint (or Python AJV) for frontmatter validation, Python 3.10+ (uv), SQLite 3.45+ with FTS5/sqlite-vec, OpenAI /v1-compatible LLM gateway (OpenRouter).
Technical Risks: sqlite-vec cross-platform wheel friction (mitigated by graceful FTS5-only fallback); provider prefix-cache TTL expiry during slow multi-step audits (mitigated by static top-prefix ordering & 1-hour Anthropic TTL option).
Exit Criteria: (1) Complete ≥50,000-word benchmark novel drafted and edited end-to-end across both Hermes and Claude Code; (2) Instance CED ≤ 2.5 per 10K words; (3) 0 Tier 0/3b unauthorized writes; (4) 100% skills-ref validate & schema pass rate; (5) Line-edit churn ≤ 15% and 0 stet_lock violations.
Phase 2: v1.0 Production — Mediated 5–2–3 Orchestration, Durable Workflows & Web Dashboard (Weeks 9–16)
Objectives: Scale reliably to 100K+ word novels with durable crash-recovery, visual author UX, full Gardener/Architect fluidity, and anti-flattening telemetry.
Key Deliverables: 5–2–3 Adaptive Orchestrator, Temporal/LangGraph checkpoint-replay + Saga compensatory rollback, Web Workspace Dashboard (Artifact Explorer, Plot DAG, Epistemic Matrix, Diff/Cuts UI, Cost/Canary Console), Persistent BookNLP MCP daemon, SymbolicThought 7-rule KG validator, Copyediting/Proofreading (SKL-015), EPUB/DOCX/PDF export (FR-058), 3-stage Skill Trust Gate (FR-013).
Included Features: All 19 P1 functional requirements (FR-003, FR-005, FR-006, FR-013, FR-023, FR-031, FR-033, FR-035, FR-039, FR-040, FR-046, FR-049 Web, FR-051–FR-054, FR-057, FR-058, FR-060).
Dependencies: Phase 1 exit criteria met; Temporal/LangGraph runtime; BookNLP local container/daemon; Pandoc/WeasyPrint export pipeline.
Technical Risks: BookNLP F1 drop (0.74–0.77) on non-normative/FID fiction (mitigated by pov_character_id Layer B routing and advisory diff warnings); Saga rollback blast-radius cost (mitigated by soft TKG retraction + Tier 2 HITL gate).
Exit Criteria: (1) 100,000-word novel run achieves ≥50% reduction in editorial annotations vs. unassisted baseline (R14); (2) Simulated worker crash recovers cleanly from checkpoint with zero duplicate LLM calls; (3) Cost per 100-page arc ≤ $35–$50 under heterogeneous routing.
Phase 3: v1.5 Commercial, Genre & Multi-Book Series Scale (Weeks 17–24)
Objectives: Support 500K–5M+ word multi-book series, specialized commercial/genre intelligence, ensemble character simulation, and epistemology-indexed preference verifiers.
Key Deliverables: Scale Backend (Postgres+pgvector / Neo4j + HippoRAG 2 PPR, FR-032), SKL-013 (Genre Positioning & Trope KB), SKL-014 (Nonlinear Epistemic Syuzhet Scheduler), SKL-016 (Retention & Hook Auditor), SKL-017 (Writers' Room Ensemble), SKL-018 (Series Recap & Bitemporal Retcon), Epistemology-indexed Blind A/B Verifiers (FR-047), Held-Out Skill Regression Guard (FR-016), External Research Vault (FR-059).
Included Features: All 12 P2 functional requirements (FR-007, FR-008, FR-015, FR-016, FR-032, FR-047, FR-059 + optional/advanced skills).
Dependencies: Phase 2 exit criteria met; HippoRAG 2 / Postgres+pgvector deployment; trained RM endpoints (LitBench / RM-R1 / CrEval-14B or API equivalents).
Technical Risks: Multi-book retcon cascade complexity (R11 RECON ≤22.4% non-Oracle ceiling — mitigated by deterministic BFS over dependency_edges + HITL dirty-chapter queue); Writers' Room token cost (~10x — mitigated by complexity: ensemble gating).
Exit Criteria: (1) 3-book (250K+ word) test series executes spoiler-free Book 2 recap and non-destructive Book 1 retcon with 100% BFS blast-radius recall; (2) Blinded human reader preference ≥60% over unassisted frontier prompting (R14, R15).
Phase 4: v2.0 Studio Collaboration & Ecosystem (Weeks 25+)
Objectives: Multi-author studio workflows, self-hosted LiteLLM gateway (>$3,600/mo spend tier), fine-tuned style/character LoRA adapters (StyleRemix <=4 axes, StoryWriter-9B distillation), and signed community skill registry.
Exit Criteria: Multi-user concurrent studio deployment with RBAC, audit logs, and verified zero-regression skill marketplace.
3. Dependency-Aware Implementation Backlog (Epics → Engineering Tasks)
Epic 1: Artifact Workspace, Schemas & Deterministic Immune System (Weeks 1–2)
Features: FR-017, FR-018, FR-019, FR-020, FR-021, FR-024.
Engineering Tasks:
ENG-101: Implement novel-harness init scaffolding novel-workspace/, .gitattributes (*.md diff=prose), .gitignore, and .harness/scene_queue.json. (AC: Idempotent init; word-diff verified.)
ENG-102: Author all 12 JSON Schemas (Draft 2020-12) in .schemas/ and wire eslint-plugin-markdown-frontmatter-schema + wiki_lint.py. (AC: 100% catch rate on synthetic broken-link, Tier 1→2 citation, and schema fixtures.)
ENG-103: Implement dual-boundary Tier 0/3b write protection (.claude/settings.json permissions.deny, .hermes/ approval hooks, Git pre-commit hook). (AC: Agent write to series/locked/ or raw/ blocked at both layers.)
ENG-104: Build .index/workspace.sqlite incremental WAL indexer (files, chunks, chunks_fts, chunks_vec with FTS5 fallback, bitemporal_facts, item_ledger, dependency_edges) + recursive staleness CTE + 5-step .harness/init.sh. (AC: Deterministic rebuild from scratch <5s on 100K words; 3-hop staleness <50ms.)
Epic 2: 3-Plane Bitemporal Memory, Hybrid RAG & Context Assembly (Weeks 2–4)
Features: FR-022, FR-025, FR-026, FR-027, FR-028, FR-029, FR-030.
Engineering Tasks:
ENG-201: Implement bitemporal 3-plane query engine (Canon_True, Belief[POV] <= T_scene, Syuzhet_Revealed) and Key-Item FSM (S_i(t)). (AC: 0% secret leak on FANToM leave-and-rejoin tests; 100% point-in-time historical accuracy.)
ENG-202: Build Two-Stage Contextual Hybrid RAG pipeline (250–400-tok chunks with situating headers, BM25 + Dense → RRF k=60 → Cross-Encoder >=0.20 → chronological re-sort, coordinate hard-filter <= book/ch). (AC: <250ms local query; zero future-chapter leaks.)
ENG-203: Build Tier 0 Context Assembler (<=32K–64K hard cap, static immutable top prefix for 90–95% caching, ~80-tok user-turn A-anchor) + OpenAI /v1 gateway wrapper (FR-056). (AC: Byte-identical static prefix across consecutive scenes; cache-hit telemetry logged.)
ENG-204: Build Async Post-Chapter Sleep-Time Consolidator (ADD/UPDATE/DELETE/NOOP, FactTrack pre/post-fact validation, CAHM summaries, .harness/proposals/ staging). (AC: Drafting agent has 0 DB write perms; every proposal cites raw/ or locked.)
Epic 3: Local MCP Server, Framework Adapters & 12 Core Portable Skills (Weeks 3–6)
Features: FR-001, FR-002, FR-004, FR-009–FR-012, FR-014, FR-055.
Engineering Tasks:
ENG-301: Build Local MCP Server (2026-07-28) wrapping query_bible, check_staleness, validate_schema, commit_scene_canon_delta, plus thin .claude/, .hermes/, and agents/openai.yaml adapters. (AC: Identical tool invocation on Hermes and Claude Code.)
ENG-302: Author Macro Planning Skills (SKL-001–SKL-004) + PEP 723 validation scripts (validate_premise.py, validate_character_ledger.py, check_world_budget.py, validate_plot_dag.py). (AC: All pass skills-ref validate & --dry-run.)
ENG-303: Author Unified Scene Execution & Sync Skills (SKL-005–SKL-009) enforcing <=2 conditional references/ (<=1,500 tok), Dual-Part A2A handoff (FR-037), P90 linter (FR-041), and 4-Step Read-Before-Write Grapher. (AC: Scene compliance ±15% words, 0 withheld leaks, 0 pathological P90 hits.)
ENG-304: Author Core Editorial Skills (SKL-010–SKL-012) + Tiered Skill Router (<=3 active skills/turn, depth-1 enforcement, Skill++ negative triggers). (AC: Zero-diff verified on SKL-010; SKL-012 blocked when structure_locked == false.)
Epic 4: Macro-SOP Control, Evaluation Gates & CLI HITL Queue (Weeks 6–8)
Features: FR-034, FR-036–FR-038, FR-041–FR-045, FR-048, FR-049 (CLI), FR-050.
Engineering Tasks:
ENG-401: Implement Macro-SOP State Machine, heterogeneous role routing (T <= 0.1 auditors), max_revisions = 2 circuit breaker, and k >= 15 / t mod 40 = 0 stall timers. (AC: Halts deadlocks at rev == 2 in 100% of tests.)
ENG-402: Implement 10K terminal-window ConStory-Checker + DOME 5-rule Conflict Analyzer + Metadata-Blinded Critic runner (DeCRIM selective loop). (AC: Catches injected contradictions at 100K prefix; strips author/date metadata.)
ENG-403: Implement Two-Regime Editorial Engine (STRUCTURAL_FREEZE, AST macro ops, paragraph-scoped SEARCH/REPLACE 2–3 variants, GATE-LINE-03, decision_log.jsonl anti-oscillation) + CLI HITL Approval Queue. (AC: Rejects churn > 0.15, stet_lock breaches, and A -> B -> A oscillation.)
ENG-404: Execute MVP End-to-End 50K-word Validation Run across Hermes and Claude Code. (AC: Meets all Phase 1 Exit Criteria.)
Epic 5: Production Orchestration, Web UI & Multi-Book Scale (Weeks 9–24)
Features: All P1 (FR-003, FR-005, FR-006, FR-013, FR-023, FR-031, FR-033, FR-035, FR-039, FR-040, FR-046, FR-049 Web, FR-051–FR-054, FR-057, FR-058, FR-060) and P2 (FR-007, FR-008, FR-015, FR-016, FR-032, FR-047, FR-059).
Engineering Tasks: ENG-501 Temporal/LangGraph + SagaLLM durability; ENG-502 Web Dashboard + Plot DAG/Epistemic Explorer + Cuts/Diff UI; ENG-503 Persistent BookNLP MCP daemon + SymbolicThought 7-rule KG; ENG-504 Anti-Flattening Canary & 100-Endings Forecaster; ENG-505 Export Pipeline (.epub/.docx/.pdf); ENG-506 Scale Backend (Postgres+pgvector/Neo4j + HippoRAG 2 PPR) + SKL-013–SKL-018.
4. Open Questions & Provisional Decisions Requiring Prototyping
Cross-Lingual Calibration (R01, R15): Maisto 33-feature stylometry, MUSE P90 masterwork thresholds, and Anti-Flattening Canary floors (StyleDistance, GoEmotions) are English-calibrated. Prototype Needed: Benchmark P90 and stylometric drift on Indonesian and other non-English literary corpora before enabling hard gates for non-English novels.
BookNLP + pov_character_id FID Disambiguation (R13): Routing unquoted Free Indirect Discourse to Layer B via pov_character_id is an unbenchmarked architectural hypothesis. Prototype Needed: Evaluate false-positive canon error rate on 20 high-FID literary scenes (e.g., Austen/Woolf style).
100-Endings Compute Budget at Novel Scale (R06, R08): Running 20–100 continuations across 5–10 checkpoints per chapter has not been benchmarked on 100K-word novels. Provisional Decision: Restrict to 20 fast-model continuations at act/midpoint boundaries (Tier 3 async telemetry) until cost/precision curves are measured.
max_churn_ratio = 0.15 & epsilon in [0.02, 0.03] Fiction Calibration (R16): max_churn_ratio is an engineering heuristic (Einsohn light-to-medium copyedit) and epsilon was derived from 65 ICML abstracts. Prototype Needed: Calibrate empirically on 50 human-edited fiction chapters.
Contextual Hybrid RAG vs. HippoRAG 2 Crossover Threshold (R11): No head-to-head benchmark compares Anthropic Contextual Retrieval against HippoRAG 2 on NovelQA at equalized token budgets. Provisional Decision: Default to Contextual Hybrid RAG <=200K words and activate HippoRAG 2 PPR >200K words or on explicit mystery-genre flag.
Multi-Book Series Bible Partitioning (R12): Single series/bible/ may incur merge contention in 5+ book series with hundreds of minor NPCs. Provisional Decision: Support optional books/<id>/local-bible/ for single-book minor NPCs while keeping major recurring cast in series/bible/.
