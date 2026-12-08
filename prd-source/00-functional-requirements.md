Functional Requirements Catalog (FR-001–FR-060) — Novel-Harness
Document ID: NH-PRD-FR-006Version: 1.0Date: 2026-12-08Master Reference: 00-master-prd-agentic-novel-writing-harness.mdPriority Scale: P0 (MVP Blocker) | P1 (Core v1.0 / Scale) | P2 (Enhanced / Specialized) | P3 (Future / Enterprise)
Subsystem A — Literary Intelligence & Craft (FR-001–FR-008)
ID
Feature Name
Description & User Story
Expected Behavior (Inputs → Outputs)
Dependencies
Acceptance Criteria
Pri
Research
FR-001
Paired Constraint Engine
Project-level negative (preclude) and positive (promote) craft rules.

Story: As an author, I want to ban RLHF clichés and enforce world-logic rules so drafts avoid generic resolutions.
In: craft/constraints.yaml.

Out: Validated constraint block injected into Tier 0 prefix & checked by Layer 1/2 auditors.
FR-017
Rejects malformed YAML; flags banned clichés/miracle-turns in post-draft audit; static mid-session for prefix caching.
P0
R01 §5, §7
FR-002
Character Psychology Engine (psych_engine)
Structured HEXACO [mean, sd], SDT needs, Schwartz conflicts, Wound/Lie/Want/Need/Truth, and CAPS if-then rules.

Story: As a novelist, I want characters whose actions follow grounded psychological traits and situational triggers.
In: Character brief + premise-contract.json.

Out: Schema-valid char-<slug>.md frontmatter + character-arc-ledger.json.
FR-017, FR-018
validate_character_ledger.py enforces want != need, 1-sentence Lie, valid [mean, sd] bounds, and non-empty prohibitions.
P0
R02 §1, §7; R13 §4.2
FR-003
SymbolicThought 7-Rule Relationship Graph
Enforces formal relationship logic (Symmetry, Inversion, Composition, Hierarchy, Incompatible, Asymmetric, Exclusive) plus (anxiety, avoidance) & IPC coordinates.

Story: As an author, I want contradictory character relationships caught automatically.
In: Character relationship edges.

Out: Validated relationship graph + conflict list.
FR-002, FR-025
validate_kg.py detects 100% of synthetic exclusivity/symmetry violations in unit tests in <100ms.
P1
R02 §5, §8
FR-004
Multi-Tradition Structural Template Library
Parameterizes macro-structure across 3-Act, Freytag, Kishōtenketsu, 7-Point, Save the Cat!, TRIPOD, and custom.

Story: As a literary or international author, I want non-Western and nonlinear structures supported without forcing Save the Cat.
In: genre_tradition_profile + target_words.

Out: Parameterized beat-sheet.json honoring locked: true author beats.
FR-017
Supports all 6 built-in profiles; never overwrites locked: true beats; passes validate_plot_dag.py.
P0
R05 §2; R13 §4.1
FR-005
Bounded Orthogonal Style Control & Voice Profile
Extracts author-anchored stylometric baseline (craft/voice-profile.json) and caps active StyleRemix steering axes at <=4.

Story: As an author, I want my prose voice preserved without fluency collapse.
In: Sample manuscript/chapters + style config.

Out: voice-profile.json (contraction rate, 1st-person density, sentence variance, function words) + axis cap check.
FR-017
Hard-blocks >4 simultaneous style axes; flags proposals with `
d
> 0.5` drift on protected markers.
FR-006
5-Tuple Appraisal & Emotional Contract Compiler
Compiles {target_hope, target_fear, epistemic_asymmetry, valence_contrast, mixed_affect_goal} and ADT moral tallies per scene.

Story: As an author, I want emotional payoffs earned by prior causal setups rather than flat sentiment.
In: sc-YY.yaml + plot-graph.json + ADT ledger.

Out: Validated appraisal_vector with prepaid_setup_nodes.
FR-004, FR-026
Rejects high-intensity payoff scenes citing <2 prior causal setup nodes unless author overrides.
P1
R09 §1, §9
FR-007
Genre Contract & 3-Layer Trope KB
Encodes 12 Content Genre obligatory scenes, ~70/30 hybrid spine rules, and Trope-Inversion Matrix.

Story: As a commercial author, I want my novel to satisfy reader genre contracts while avoiding tired clichés.
In: Genre profile + beat-sheet.json + premise.

Out: genre-contract-audit.json + mandatory novelty_delta.
FR-004
Verifies 100% obligatory-scene mapping (e.g., HEA/HFN, fair-play clues) and non-empty novelty_delta.
P2
R08 §1, §3, §7; R17 §9
FR-008
Stage 1 Commercial Positioning Brief Generator
Produces craft/positioning-brief.json (BISAC, 7 keywords, 0.2s cover spec, 4-layer 150–170w blurb, 2-axis comp matrix) without bestseller probability scores.

Story: As an indie author, I want packaging aligned to my target reader persona.
In: premise-contract.json + reader persona.

Out: craft/positioning-brief.json.
FR-007
Blurb strictly 150–170 words, bold hook 12–24 words, 6 comps (3 subject/3 style), zero binary bestseller scores.
P2
R17 §5, §9.2
Subsystem B — Agentic Skills & Routing (FR-009–FR-016)
ID
Feature Name
Description & User Story
Expected Behavior (Inputs → Outputs)
Dependencies
Acceptance Criteria
Pri
Research
FR-009
AAIF Portable Core Skill Packaging
Packages all skills in .agents/skills/<name>/ using strictly 6 core YAML fields (SKILL.md <500 lines) + PEP 723 scripts/.

Story: As a developer, I want skills to run unchanged across Hermes, Claude Code, and Codex.
In: Skill directory.

Out: Validated portable skill bundle passing skills-ref validate.
None
100% of SKL-001–SKL-018 pass skills-ref validate with zero non-spec keys in core YAML.
P0
R12 §9.2; R13 §3.3, §7.1
FR-010
Deterministic PEP 723 Script CLI Contract
All skill scripts/*.py implement non-interactive CLI contract (no TTY, --help, stderr errors, JSON stdout, --dry-run).

Story: As an agent runtime, I need deterministic, machine-parseable tool outputs.
In: CLI flags + artifact paths.

Out: JSON stdout + standardized exit codes (0 pass, 1 schema error, 3 invariant violation).
FR-009
Every script passes automated uv run scripts/*.py --help and --dry-run CI smoke tests.
P0
R13 §1.5, §7.2
FR-011
Active Skill Cap & Depth-1 Execution Guard
Enforces <=3 active skills per turn, <=2 conditional references/ (<=1,500 tok) in SKL-005, and zero recursive skill nesting.

Story: As a system architect, I want to prevent instruction-hierarchy collapse and token blowup.
In: Skill invocation request.

Out: Approved execution or hard rejection with actionable error.
FR-009
Blocks >3 concurrent skills or recursive depth >1 invocations; logs token count of loaded references/.
P0
R13 §1.1, §1.5, §5.1
FR-012
Tiered Skill Router & Skill++ Exclusions
Routes N<=25 skills via stage pre-filter + L1 YAML negative triggers; scales to bi-encoder + listwise rerank for N>25.

Story: As an agent, I want accurate skill selection without bloating startup context.
In: Current lifecycle stage + task query.

Out: Ranked skill selection (top-1..3).
FR-009, FR-011
Startup metadata stays <=2,500 tokens for 18 skills; negative triggers prevent cross-stage invocation (e.g., line-edit during ideation).
P0
R13 §2.1, §2.4
FR-013
3-Stage Skill Supply-Chain Trust Gate
CI/CD gate validating schema, isolated script dry-run, and SHA-256 hash pinning / prompt-injection scan (SkillSpector).

Story: As a user installing community skills, I want protection against malicious prompt injections.
In: New/updated skill bundle.

Out: Signed SHA-256 lockfile entry or blocked installation.
FR-009, FR-010
Blocks any skill with modified unpinned hash or flagged injection pattern before execution.
P1
R13 §3.3, §7.3
FR-014
Unified Single-Pass Scene Writing Skill (SKL-005)
Drafts full scene prose in one pass with conditional SKL-006/SKL-007 reference injection and `--mode architect
gardener`.

Story: As an author, I want cohesive scenes without robotic seams between dialogue and narration.
In: sc-YY.yaml + Tier 0 context + <=2 refs.

Out: drafts/ch-XX/sc-YY.md + compliance JSON.
FR-011, FR-024, FR-027
Produces prose within ±15% word budget, zero leaked information_withheld[], and 0 persistent memory writes during drafting.
P0
FR-015
Writers' Room Ensemble Skill (SKL-017)
Spawns <=6 isolated ECP Character Specialist proposals for complexity: ensemble scenes before single-writer synthesis.

Story: As an author writing complex multi-character confrontations, I want distinct agendas without echoing.
In: sc-YY.yaml (complexity: ensemble) + per-actor Belief[char].

Out: ensemble-proposals.json → SKL-005.
FR-002, FR-014, FR-026
Enforces N <= 6 actors, 0% cross-actor belief leak, and restricts execution strictly to complexity: ensemble scenes.
P2
R04 §3.3; R12 §9.1; R14 §2.2
FR-016
Held-Out Skill Regression Guard
Evaluates any skill prompt/rule update against a golden-scene .jsonl suite before promoting.

Story: As a harness maintainer, I want to prevent prompt tweaks from silently degrading continuity or voice.
In: Modified SKILL.md + golden .jsonl suite.

Out: Regression pass/fail report + auto-rollback on drop.
FR-009, FR-041
Automatically rejects skill changes that degrade golden-scene compliance or CED beyond threshold.
P2
R14 §2.3; R15 §7.4; R16 §5.3
Subsystem C — Artifact Workspace & Storage (FR-017–FR-024)
ID
Feature Name
Description & User Story
Expected Behavior (Inputs → Outputs)
Dependencies
Acceptance Criteria
Pri
Research
FR-017
Canonical Git Workspace Scaffolding & .harness/init.sh
Initializes novel-workspace/ tree, .gitattributes (*.md diff=prose), .gitignore, .schemas/, and 5-step idempotent init.sh.

Story: As an author, I want a single command to bootstrap or recover a valid novel repository.
In: novel-harness init <project> or .harness/init.sh.

Out: Complete directory tree, valid schemas, rebuilt SQLite index, orientation summary.
None
Idempotent across repeated runs; clears dead-PID .locks/; completes startup checks in <5s on 100K-word repo.
P0
R12 §5, §7.4; R16 §5.2
FR-018
Layer 1 Frontmatter & Wiki-Lint Immune System
Zero-LLM validation via eslint-plugin-markdown-frontmatter-schema (Draft 2020-12) + wiki_lint.py (links, kebab-case, tier hygiene, uncited canon, stale_after).

Story: As an architect, I want structural/schema errors blocked before any LLM token is spent.
In: Staged/workspace Markdown & JSON files.

Out: Pass/fail exit code + JSON defect report.
FR-017
Catches 100% of broken wiki-links, Tier 1→Tier 2 illegal citations, invalid kebab-case, and schema violations with zero LLM calls.
P0
R12 §6.1, §7.3
FR-019
Four-Tier Authority Enforcement
Dual-boundary write protection blocking agent edits to Tier 0 (craft/, series/locked/) and Tier 3b (books/*/raw/).

Story: As an author, I want hard guarantees that agents cannot silently alter my locked canon or final prose.
In: Agent file write/edit call or git commit.

Out: Hard denial via harness (permissions.deny/hooks) AND Git pre-commit/CI hook.
FR-017
Simulated agent write attempts to series/locked/ or books/book-01/raw/ fail at both harness and Git layers.
P0
R12 §6.2, §7.1
FR-020
Disposable WAL SQLite Derived Index
Maintains gitignored .index/workspace.sqlite (WAL, files SHA-256 hash, chunks, chunks_fts, chunks_vec, bitemporal_facts, item_ledger, dependency_edges).

Story: As a writer, I want fast hybrid search and temporal queries with zero database ops.
In: Repo Markdown/JSON files.

Out: Incrementally updated .index/workspace.sqlite + auto-generated index.md catalogs.
FR-017, FR-018
Deleting .index/workspace.sqlite and running init.sh deterministically reproduces identical index; graceful fallback to FTS5 if sqlite-vec unavailable.
P0
R12 §3
FR-021
Recursive CTE Staleness Propagation
Flags downstream plans/bible files stale: true whenever an upstream dependency's SHA-256 hash changes.

Story: As an author revising Chapter 2, I want to immediately see every downstream scene affected.
In: Updated file path + dependency_edges.

Out: List of impacted downstream paths marked stale: true.
FR-020
Multi-hop dependency change propagates accurately across ≥3 hops in <50ms via SQLite recursive CTE.
P0
R12 §7.3
FR-022
Staged Canon Promotion Proposals (.harness/proposals/)
All bible mutations stage as human-readable YAML-patch diffs citing books/*/raw/ sources until Tier 2 HITL approves.

Story: As an author, I want to review and approve every canon update before it enters my Series Bible.
In: Validated SceneDelta.v1 from SKL-009.

Out: .harness/proposals/prop-<date>-<scene>.md → applied to series/bible/ only on approval.
FR-019, FR-020
Rejects proposals citing drafts/ or planning/ instead of raw/ (unless pre-Ch.1 locked setup); atomic commit on approval.
P0
R12 §6.2–6.3
FR-023
Concurrency Isolation (mkdir Lock & git worktree)
Serializes low-concurrency writes via atomic mkdir .locks/vault-write.lock + Log-<agent>.md; isolates 2–4 parallel workers via git worktree + SQLite claim-once batons.

Story: As a power user running parallel worldbuilding/audits, I want zero lost writes or merge corruption.
In: Concurrent worker write/claim requests.

Out: Lock acquisition or clean worktree branch (feat/<scope>).
FR-017, FR-020
Zero lost writes under 4 concurrent worker stress test; stale lock cleared automatically if PID dead.
P1
R12 §7.2
FR-024
Structured JSON Work Queue & Append-Only Progress Log
Replaces Markdown checklists with .harness/scene_queue.json + append-only .harness/progress.txt (tail -n 30) + .harness/cuts_archive.md.

Story: As a long-running agent, I need corruption-resistant task tracking across session restarts.
In: Scene completion/cut events.

Out: Schema-valid scene_queue.json update, appended progress.txt line, preserved cuts.
FR-017, FR-018
Validates against scene-queue.schema.json; session restart resumes exact next incomplete scene with 0 duplicate drafts.
P0
R12 §3, §5, §7.4; R16 §4.1
Subsystem D — Narrative Memory & Context Engineering (FR-025–FR-032)
ID
Feature Name
Description & User Story
Expected Behavior (Inputs → Outputs)
Dependencies
Acceptance Criteria
Pri
Research
FR-025
Dual-Timeline Bitemporal State Store
Tracks story_valid_from/to (fabula), syuzhet_order (discourse), and tx_recorded_from/to (transaction/retcon) without destructive history erasure.

Story: As a series author, I want to retcon a fact without corrupting historical audit trails.
In: State assertions or retcon commands.

Out: Versioned rows in bitemporal_facts; retcons set tx_recorded_to = NOW().
FR-020
Point-in-time queries at any (story_tick, tx_time) return exact historical truth (100% historical accuracy on synthetic retcon suite).
P0
R10 §2; R11 §4.3, §5.3
FR-026
3-Plane Epistemic Isolation (Canon_True / Belief[char] / Syuzhet_Revealed)
Hard-filters drafting context to Belief[POV] at learned_story_tick <= T_scene, keeping unrevealed Canon_True out of POV prompts.

Story: As an author, I want dramatic irony without characters magically knowing secrets they never witnessed.
In: (book, ch, sc, pov_char_id).

Out: Epistemically sealed state slice excluding unaware facts.
FR-025
0% secret leakage in synthetic leave-and-rejoin (FANToM-style) test scenes; character lies routed to Belief[char], not canon errors.
P0
R10 §3; R11 §4.3; R13 §5.1
FR-027
Bounded Prefix-Cached Tier 0 Context Assembler
Assembles working prompts strictly <=32K–64K tokens in static-top / volatile-bottom order + ~80-token user-turn identity A-anchor.

Story: As a user watching API costs, I want 90%–95% cache hits and zero Lost-in-the-Middle neglect.
In: Scene card + static canon + retrieved chunks + prior tail.

Out: Token-budgeted prompt payload with cache-breakpoint markers.
FR-020, FR-026, FR-028
Enforces hard <=64K cap (default 32K); byte-identical static prefix across consecutive scenes in a chapter; <=20 (target 5–10) chrono-sorted chunks.
P0
R02 §8; R11 §1.3, §2.1
FR-028
Two-Stage Contextual Hybrid RAG
Indexes 250–400-token chunks with situating headers [Book, Ch, Sc | POV | Loc | Items]; queries BM25 + Dense → RRF (k=60) → Cross-Encoder (>=0.20 sigmoid floor) → chronological re-sort.

Story: As an agent drafting Ch. 24, I need verbatim callbacks from Ch. 3 without lexical-mismatch misses.
In: Scene query + coordinate cap <= (book, ch).

Out: Top 5–10 chronologically ordered verbatim chunks with source_chunk_id.
FR-020
Hard-filters out future chapters (<= target_coord); retrieval latency <250ms local; returns verbatim text with provenance IDs.
P0
R11 §3.3; R12 §8.2
FR-029
Key-Item FSM (S_i(t)) & Pattern/Obligation Ledger
Tracks physical items (`active
lost
destroyed
transferred) and Chekhov/foreshadow obligations (candidate -> accepted -> bound -> retired`).

Story: As a mystery author, I want every planted clue and object tracked until paid off.
In: Scene deltas.

Out: Updated item_ledger + obligations.json alerts for unclosed threads approaching climax.
FR-025
FR-030
Two-Speed Post-Chapter Sleep-Time Consolidator
Keeps drafting agent read-only to persistent memory; runs async post-chapter ADD/UPDATE/DELETE/NOOP, FactTrack pre/post-fact checks, CAHM summaries, and trust-scored sanitization.

Story: As an architect, I want to eliminate inline tool distraction and memory poisoning.
In: Completed chapter + ephemeral scratchpad.

Out: Validated .harness/proposals/ + CAHM summaries (source_chunk_id anchored).
FR-022, FR-025, FR-028
Drafting agent has 0 write permissions to bitemporal_facts; every CAHM summary node carries valid source_chunk_id.
P0
R11 §5.1–5.2
FR-031
Register-Scoped Lossless Compression
Protects verbatim ~4K-char Style Anchors and active prose tails from compression; restricts perplexity pruning (LLMLingua-2) strictly to secondary lore (comp(ref_i)).

Story: As a novelist, I want long-series compression that never flattens my prose rhythm.
In: Secondary lore vs. Style Anchor/prose tail.

Out: Compressed lore notes; bit-for-bit untouched Style Anchors.
FR-027
Automated test verifies 0% token pruning on Style Anchors and active prose tails.
P1
R11 §3.1–3.2
FR-032
Optional Scale Backend (HippoRAG 2 PPR + Postgres/Neo4j)
Pluggable Tier 2 router activating passage-linked Personalized PageRank (PPR) when corpus >200K tokens or 3+ hop causal queries dominate.

Story: As a 5-book fantasy author, I need multi-hop causal bridging across 500K+ words.
In: Multi-hop causal query across >200K corpus.

Out: Passage-linked verbatim chunks (~1,000 tok budget) merged into Tier 0.
FR-020, FR-028
Switches cleanly via config without changing SKILL.md or MCP tool schemas; returns full original passages, never lossy triplets alone.
P2
R11 §4.2–4.3; R12 §8.1; R14 §7.3
Subsystem E — Orchestration & Workflows (FR-033–FR-040)
ID
Feature Name
Description & User Story
Expected Behavior (Inputs → Outputs)
Dependencies
Acceptance Criteria
Pri
Research
FR-033
Length-Regime Adaptive Orchestrator (5–2–3 Hybrid)
Runs single frontier agent + skills <10K words; activates 5–2–3 Mediated Hybrid (single-writer prose + persistent state/verification agents) at >=10K words.

Story: As a user writing both short stories and 100K novels, I want zero over-engineering on shorts and full rigor on novels.
In: Project target_words & current word count.

Out: Selected orchestration topology & role bindings.
FR-012, FR-024
Auto-selects single-agent <10K words and 5–2–3 hybrid >=10K words; configurable override supported.
P1
R14 §1.1, §2.1
FR-034
Deterministic Macro-SOP State Machine & Stall Timers
Enforces phase transitions, exclusive write-locks (D_t <= completed_tasks), and MAGNET stall (k >= 15) / domain-shift (t mod 40 = 0) timers.

Story: As an autonomous runner, I must never enter infinite loops or skip prerequisite phases.
In: Current phase state + task completion events.

Out: Validated phase transition or forced Goal Generator intervention.
FR-024, FR-033
Blocks illegal phase skips (e.g., Line Edit before STRUCTURAL_FREEZE); fires stall escape at k == 15.
P0
R14 §1.3, §4.2
FR-035
Kahn's DAG Batching & Read-Only Blackboard (β -> β_r)
Parallelizes decoupled worldbuilding/audit tasks in batches (2–10, ideal 6) and serves >100-entity lore via read-only two-board Blackboard.

Story: As a worldbuilder, I want fast parallel lore generation without race conditions.
In: Worldbuilding/audit DAG + lore query.

Out: Batched validated entities + read-only β_r answers.
FR-023, FR-034
Enforces D_t <= completed_tasks; read-only Blackboard cannot mutate series/bible/.
P1
R14 §3.1, §4.1
FR-036
Heterogeneous Role-to-Model Routing
Routes Executive/Planning to Frontier Reasoning, Prose to Frontier Creative, Character Sim to 30B/LoRA, and Auditing/Extraction to Fast Reasoning (T <= 0.1).

Story: As a budget-conscious author, I want frontier prose quality at ~$30/100p economics.
In: Role config YAML + OpenAI /v1 gateway.

Out: Per-role API calls with configured model, temperature, and token cap.
FR-056
Allows per-role model/temperature overrides outside Git; enforces T <= 0.1 on Continuity/QA/Extractor roles.
P0
R12 §9.3; R14 §2.3, §7.3
FR-037
Dual-Part A2A Handoff (Part 0 Prose + Part 1 Extractor)
Separates unconstrained Markdown prose drafting (Part 0) from T <= 0.1 Pydantic SceneDelta.v1 extraction (Part 1) with source-span grounding.

Story: As a writer, I want natural prose uncorrupted by inline JSON syntax constraints.
In: SKL-005 prose output.

Out: Validated dual-part artifact (Part 0 MD + Part 1 JSON).
FR-014, FR-036
Part 0 contains zero JSON wrappers; Part 1 passes Pydantic validation with verbatim evidence_spans.
P0
R13 §4.1; R14 §3.3
FR-038
Bounded Critic Loop & Circuit Breaker (max_revisions = 2)
Caps automated inner scene/continuity revision loops at max_revisions = 2 (<=3 retries for deterministic schema syntax), escalating deadlocks to Tier 2 HITL.

Story: As a user, I want to prevent runaway API spend from endless self-critique loops.
In: Continuity/Editorial failure signal.

Out: Retry (rev < 2) or Tier 2 HITL interrupt (rev == 2).
FR-034, FR-042
Hard circuit breaker halts loop at rev == 2 in 100% of synthetic deadlock tests.
P0
R14 §5.2; R16 §4.2
FR-039
Durable Checkpoint-Replay & Saga Compensatory Rollback
Persists workflow checkpoints (thread_id / Temporal Entity Workflow) and executes reverse compensation (C_n ... C_1 over S_A/S_O/S_D) on approved cross-chapter rollbacks.

Story: As an author pausing a run for 3 days or rolling back a broken twist, I want zero lost state.
In: Crash/resume signal or HITL-approved rollback.

Out: Exact checkpoint resume or retracted TKG deltas + dirty-chapter queue.
FR-025, FR-034, FR-050
Thin interrupt() gate nodes never re-run upstream LLM calls on Command(resume=...); Saga cleanly retracts S_D dependents.
P1
R14 §5.3, §6.2
FR-040
Gardener-to-Architect Mode Switching
Supports --mode gardener (seed + emergent KG + advisory probes) and mid-novel pivot freezing story_bible_kg into a forward beat-sheet.json.

Story: As a discovery writer, I want to draft freely in Act I and structure Act II–III once my story emerges.
In: Mode switch command + drafted scenes.

Out: Frozen KG entities + generated forward beat-sheet.json from open obligations.
FR-014, FR-029, FR-034
Preserves 100% of drafted Gardener prose and extracted entities during pivot; generates valid forward DAG.
P1
R13 §7.4
Subsystem F — Evaluation & Editorial QA (FR-041–FR-048)
ID
Feature Name
Description & User Story
Expected Behavior (Inputs → Outputs)
Dependencies
Acceptance Criteria
Pri
Research
FR-041
Masterwork P90 AI-Pattern & LAMP Linter
Deterministic script flagging 20 AI-pattern families strictly above P90 of 31 masterworks (23% alert rate, exempting dialogue dashes) plus 7 LAMP idiosyncrasies.

Story: As an author, I want AI slop caught without flagging literary style as false positives.
In: Scene Markdown + masterwork-thresholds.json.

Out: Triaged JSON (protected, legal-but-optional, pathological).
FR-010
Exempts quoted dialogue dashes; achieves <=25% alert rate on reference human masterwork test fixture.
P0
R13 §5.1, §7.2; R16 §4.1
FR-042
10K Terminal-Window ConStory-Checker & DOME TKG Audit
Evaluates sliding ~10K-word terminal windows (+ global abandoned_plot_elements) across 19 continuity subtypes + DOME 5-rule Conflict Analyzer.

Story: As an author of a 100K-word novel, I need continuity checks that don't saturate past 50K words.
In: Draft chapter + NstAgent JSON state + TKG.

Out: Verbatim-cited canon-report.json with Subtype/Instance CED.
FR-025, FR-029
Detects injected contradictions at 100K-word prefix without judge saturation; cites verbatim spans.
P0
R10 §1, §6; R15 §5.3
FR-043
Isolated Metadata-Blinded Critic Suite & DeCRIM Selective Gate
Runs non-conversing critics (Plot, Continuity, Voice, Copy) with metadata stripped (VSR defense) and ICL-Const.+CoT triggering revision only on flagged spans (~25%).

Story: As an editor, I want honest, cost-efficient critique free of sycophancy and provenance bias.
In: Blinded draft + state ledger + dynamic 5-criterion rubric.

Out: Typed EditorialIssue objects in .harness/editorial_issues.jsonl.
FR-036, FR-042
Zero inter-critic chat; strips author/draft/date metadata; only overall_pass == false spans invoke reviser.
P0
R15 §3.4; R16 §3.3, §6.1
FR-044
Two-Regime Editorial Engine & STRUCTURAL_FREEZE Gate
Enforces Regime A (<=3 macro passes) → one-way STRUCTURAL_FREEZE (structural-signoff.json with SHA-256 scene hashes) → Regime B (Line -> Copy -> Proof, <=3 passes) + developmental-escalation.json.

Story: As an author, I want structure locked before paying for sentence polish.
In: editorial-roadmap.json + draft.

Out: Branch-per-pass Git commits (pass/01-dev..pass/05-proof) + structural-signoff.json.
FR-017, FR-043
Blocks SKL-012 when structure_locked == false or scene hash mismatches; escalates causal bugs cleanly.
P0
R13 §6.1; R16 §2.3, §6.1
FR-045
Two-Tier Surgical Proposal Engine & GATE-LINE-03
Emits Tier 1 AST macro ops (MOVE/MERGE/DELETE_SCENE) and Tier 2 paragraph-scoped SEARCH/REPLACE (2–3 variants) gated by 7-item commitment checklist, `
d
<= 0.5, max_churn_ratio <= 0.15, stet_lock, and epsilon in [0.02, 0.03]`.

Story: As an author, I want surgical revision choices that never erase my voice or alter factual modality.
In: EditorialIssue + target scene.

Out: RevisionProposal JSON validated by GATE-LINE-03.
FR-005, FR-044
Blocks full-passage rewrites; rejects edits violating stet_lock, churn > 0.15, or 7-item epistemic checklist; halts pass when delta < epsilon.
FR-046
Anti-Flattening Canary Telemetry & 100-Endings Forecaster
Tracks Thematic Motion CV (<=10% drop), Conflict beat ratio (>=15%), Neutral narration (<=35%), StyleDistance variance (>=0.8x human), Reagan 6-arc shape, and 100-Endings late no-rate (<0.45 alert).

Story: As a novelist, I want early warning if my AI pipeline is flattening tension or homogenizing prose.
In: Completed chapters / act corpus.

Out: Non-blocking 3-week trend telemetry report + scene-linked warnings.
FR-041
Computes all 5 canary metrics + continuation no-rate; strictly advisory with authorial override for slow-track fiction.
P1
R06 §6.4; R15 §7.5; R17 §9.4
FR-047
Epistemology-Indexed Verifier Routing & Blind A/B Eval
Routes preference evaluation to Cluster 0 (Commercial: LitBench BT) vs. Cluster 1 (Literary: RM-R1/CrEval/WQRM) with position-swapped Pass-2 Self-Debiasing.

Story: As a literary author, I don't want a commercial readability score penalizing my stylistic complexity.
In: pre_edit vs. post_edit pair + project epistemology profile.

Out: Position-swapped blind A/B verdict (advisory in Literary/Gardener modes).
FR-008, FR-043
Always swaps A/B positions; invokes Pass-2 Self-Debiasing on contested swaps; quarantines Binoculars provenance from quality gates.
P2
R15 §1.2, §3.4, §7.7
FR-048
Decision Log & Anti-Oscillation Tracker
Logs every accepted/rejected editorial decision (decision_log.jsonl) and edit hash to block A -> B -> A oscillation loops.

Story: As an author, I don't want agents repeatedly undoing and redoing the same edit across passes.
In: Approved/rejected RevisionProposal + stet flags.

Out: Appended decision_log.jsonl entry + oscillation block.
FR-045
Rejects any proposal matching a previously reverted edit hash without explicit human override.
P0
R16 §4.2
Subsystem G — User Interaction & HITL Oversight (FR-049–FR-054)
ID
Feature Name
Description & User Story
Expected Behavior (Inputs → Outputs)
Dependencies
Acceptance Criteria
Pri
Research
FR-049
Dual-Mode Interface (CLI/TUI + Web Workspace Dashboard)
Provides terminal CLI/TUI for Hermes/Claude Code power users (MVP) and a Web Dashboard (Project status, Artifact Explorer, Manuscript Editor, Character/World Browsers) in v1.1.

Story: As a novelist, I want to inspect my Story Bible, drafts, and agent activity visually or from the terminal.
In: novel-workspace/ Git repo + .index/workspace.sqlite.

Out: Synchronized CLI/TUI and Web UI views (read/write via Git/MCP).
FR-017, FR-020
CLI covers 100% of MVP workflows; Web UI reflects live Git/SQLite state with zero proprietary lock-in.
P0 (CLI) / P1 (Web)
R12 §5; R14 §6.3
FR-050
Tier 2 HITL Review & Approval Queue
Unified interface for approving/editing/rejecting .harness/proposals/, drafts/ -> raw/ promotions, STRUCTURAL_FREEZE, Saga rollbacks, and SEARCH/REPLACE variants (with word-level / CriticMarkup diff preview).

Story: As an author, I want one clean review queue to maintain creative control over canon and edits.
In: Pending proposals, interrupts, RevisionProposals.

Out: ApprovalResponse.v1 (`approve
edit
reject
respond), stet` locks, Git commits.
FR-022, FR-045
FR-051
Interactive Timeline, Plot DAG & Epistemic Matrix Explorer
Visualizes Fabula vs. Syuzhet timelines, plot-graph.json causal edges, open obligations.json threads, and Canon_True vs. Belief[char] knowledge matrices.

Story: As a mystery author, I want to visually verify who knows what at every chapter.
In: plot-graph.json, obligations.json, bitemporal_facts.

Out: Interactive DAG, timeline swimlanes, and epistemic matrix views.
FR-025, FR-026, FR-049
Highlights orphaned nuclei, unclosed Chekhov threads, and Canon_True != Belief[char] irony gaps.
P1
R05 §7.2; R09 §9.2; R10 §5
FR-052
Turning-Point Creative Fork UI (Tier 1 Steering)
Presents 2–3 causally grounded thematic/moral forks at major turning points (TP1–TP5) rather than auto-resolving ambiguity.

Story: As an author, I want to steer major story turns without micromanaging every paragraph.
In: Approaching TP node + causal preconditions.

Out: 2–3 fork options → author selection locked in beat-sheet.json.
FR-004, FR-049
Every fork satisfies upstream causal preconditions and preserves locked: true author constraints.
P1
R01 §7; R14 §6.3
FR-053
Agent Activity, Cost & Telemetry Console
Real-time visibility into active roles, token/cache hit rates (90%–95% prefix cache), cost per chapter, CED trends, and Anti-Flattening Canary dashboards.

Story: As a user running autonomous chapters, I want live cost caps and quality telemetry.
In: Gateway usage logs, SQLite/CI telemetry.

Out: Live activity stream, budget bar, and Cluster 0/1 readiness gauges.
FR-036, FR-046
Halts run via Tier 2 HITL interrupt when chapter/project spend hits user-configured budget cap.
P1
R14 §6.3; R15 §7.2
FR-054
Revision History, Snapshot Compare & Cuts Archive UI
Multi-granularity diff viewer (By Paragraph / Clause / Word) across Git pass branches with 1-click rollback and searchable .harness/cuts_archive.md.

Story: As a novelist, I want to compare Draft 1 vs. Line Edit 2 and restore any cut paragraph safely.
In: Git history (pass/*), cuts_archive.md.

Out: Side-by-side diff + non-destructive restore action.
FR-017, FR-024, FR-049
Restores any prior scene snapshot or archived cut cleanly into drafts/ with audit commit.
P1
R16 §4.1, §5.2
Subsystem H — Integrations, Portability & Publishing (FR-055–FR-060)
ID
Feature Name
Description & User Story
Expected Behavior (Inputs → Outputs)
Dependencies
Acceptance Criteria
Pri
Research
FR-055
Local MCP Server (2026-07-28) & Thin Framework Adapters
Exposes workspace queries (query_bible, check_staleness, commit_scene_canon_delta, booknlp_pretag) via local MCP + thin adapters for Hermes (.hermes/), Claude Code (.claude/), and Codex (agents/openai.yaml).

Story: As a user switching between Hermes and Claude Code, I want identical workspace tools and guardrails.
In: MCP JSON-RPC 2.0 tool calls.

Out: Deterministic JSON responses enforcing coordinate & authority boundaries.
FR-009, FR-019, FR-020
Verified end-to-end execution of SKL-005 + SKL-009 on both Hermes Agent and Claude Code against the same repo.
P0
R12 §9.2; R13 §7.3
FR-056
OpenAI /v1-Compatible LLM Gateway Integration
Routes all LLM calls through configurable OPENAI_BASE_URL / OPENAI_API_KEY (OpenRouter zero-ops default; self-hosted LiteLLM optional) with provider prefix-cache header support (Gemini, Anthropic, OpenAI).

Story: As a user, I want to bring my own API keys or local models without vendor lock-in.
In: Role alias + prompt payload.

Out: Model response + cache-hit/token/cost telemetry.
None
Zero hardcoded provider SDKs in core skills; verifies cache-read token reporting on Anthropic/Gemini/OpenAI.
P0
R11 §2.1; R12 §9.3
FR-057
Persistent BookNLP MCP Pre-Tagger Daemon
Runs BookNLP as a persistent local service pre-tagging aliases, quotes, supersenses, and realis/irrealis for SKL-009 and SKL-012 (with graceful NER/regex fallback).

Story: As a continuity auditor, I need fast entity/quote tagging without cold-start latency per scene.
In: Scene Markdown + pov_character_id.

Out: Annotated token/quote/entity JSON feeding 3-Way Epistemic Gate.
FR-055
Cold-start avoided across scenes (<500ms/scene warm); unquoted FID routed to Layer B via pov_character_id.
P1
R13 §4.1, §5.1
FR-058
Publishing & Manuscript Export Pipeline
Compiles books/<id>/raw/ into clean .md, .epub, .docx (standard manuscript format), and print-ready .pdf, plus book-XX-recap.md (SKL-018).

Story: As an author, I want to export my completed manuscript directly to standard publishing formats.
In: Accepted books/<id>/raw/ + metadata.

Out: books/<id>/outputs/<title>.{md,epub,docx,pdf}.
FR-017, FR-044
Strips YAML frontmatter/internal IDs cleanly; passes EPUBCheck validation; preserves chapter/scene breaks.
P1
R12 §5, §8.2
FR-059
External Research Source Ingestion & Citation Vault
Optional ingestion of external historical/domain research notes (Markdown/PDF/URLs) into series/research/ indexed as read-only reference chunks with provenance.

Story: As a historical/sci-fi novelist, I want agents to ground technical details in my research folder.
In: User research files in series/research/.

Out: Indexed read-only reference chunks retrievable via FR-028.
FR-020, FR-028
Strictly read-only to agents; never conflated with Canon_True story events; preserves source citations.
P2
R07 §3; R12 §3
FR-060
Diegetic Attachment Safety Boundary
Enforces non-sycophantic system-narrator boundaries separating in-story character empathy from user-facing parasocial reinforcement (CoMPASS safeguard).

Story: As a responsible platform, we must ensure emotional storytelling never manipulates user attachment.
In: User-agent chat & narrative drafting turns.

Out: Diegetically bounded prose + neutral peer assistant responses.
FR-006
System prompt & CI policy checks verify zero parasocial dependency phrasing in assistant meta-turns.
P1
R09 §9.4

