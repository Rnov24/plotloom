Agentic Literary Skills Catalog & Composition Specification — Novel-Harness
Document ID: NH-PRD-SKL-004Version: 1.0Date: 2026-12-08Master Reference: 00-master-prd-agentic-novel-writing-harness.mdPrimary Grounding: R01–R09, R12, R13, R14, R15, R16, R17, R18
1. Portable Skill Architecture & Invariants (R13)
Every skill in Novel-Harness is packaged under .agents/skills/<skill-name>/ conforming to the 6-field AAIF agentskills.io Portable Core (name, description, license, compatibility, string-only metadata, allowed-tools) so it passes skills-ref validate identically on Hermes Agent, Claude Code, and OpenAI Codex (R13 §3.3, §7.1).

Four committed architectural theorems govern all 18 skills (R13 §1.5):

Shallow Skills, Explicit Macro-Workflow: SKILL.md <500 lines (<5,000 tokens), references/ 1-level deep (<=750 tokens per conditional sheet), strictly <=3 active skills per turn (R13 SkillsBench: +16.6 pp), and depth-1 flat runtime calls (no recursive skill-to-skill nesting, which drops GPT-5.2 from 90% to 79% and doubles tokens, R13 SkillCraft).
State-Mediated Subagent Isolation: Mutable narrative state NEVER resides inside .agents/skills/; all state lives in the workspace Git vault / MCP story_bible_kg.
Compute-First, Critique-Second: Every skill offloads counting, schema checks, entity extraction, and P90 linting to PEP 723 scripts/ adhering to the 5-point CLI contract (no TTY, --help, actionable stderr, JSON stdout, idempotent --dry-run/pagination).
Deterministic Stage Gating & Skill++ Negative Triggers: Every skill declares explicit scope exclusions (Excludes:) to prevent instruction-hierarchy collapse (R13: Skill++ +23.1 pp routing accuracy).
2. Hierarchical Skill Catalog Summary (SKL-001–SKL-018)
Skill ID
Skill Name
Tier
Lifecycle Stage
Execution Topology
Primary Research Anchor
SKL-001
story-ideation
Core
Macro Planning
Two-pass (Markdown + VS -> JSON)
R01, R13 §4.2, R17
SKL-002
character-engineering
Core
Macro Planning
Schema-guided + external dossiers
R02, R13 §4.2
SKL-003
worldbuilding
Core
Macro Planning
DAG-batched + <1,500-tok invariants
R07, R13 §4.2, R14
SKL-004
plot-architecture
Core
Macro Planning
Genre-parameterized DAG + Scene Cards
R05, R06, R13 §4.2
SKL-005
scene-writing
Core
Scene Execution
Unified single-pass subagent (<=2 refs)
R06, R13 §5.1, R14
SKL-006
dialogue-subtext
Core
Scene Craft (Cond.)
Conditional references/ (<=750 tok) / Audit
R04, R13 §5.1
SKL-007
emotional-storytelling
Core
Scene Craft (Cond.)
Conditional references/ (<=750 tok) / Audit
R09, R13 §5.1
SKL-008
prose-composition
Core
Scene Polish
<=1 post-draft P90-calibrated pass
R03, R13 §5.1
SKL-009
continuity-management
Core
State & Canon Sync
4-Step Read-Before-Write Grapher
R10, R11, R13 §5.1
SKL-010
manuscript-evaluation
Core
Editorial (RO)
Isolated read-only evaluator
R13 §6.1, R15
SKL-011
developmental-editing
Core
Editorial (Macro)
Coarse-to-fine AST surgery (<=3 passes)
R13 §6.1, R16
SKL-012
line-editing
Core
Editorial (Micro)
Fabula-invariant SEARCH/REPLACE (<=3 passes)
R03, R13 §6.1, R16
SKL-013
genre-positioning-and-tropes
Optional
Commercial / Genre
Trope-Inversion Matrix + Positioning Brief
R08, R17 §9
SKL-014
epistemic-syuzhet-scheduler
Optional
Nonlinear / Mystery
Fabula-to-Syuzhet + Fair-Play Clue Gate
R05, R08, R10
SKL-015
copyediting-and-proofreading
Optional
Final Polish
Style-sheet linter + FActScore + MVES
R16 §2.2, §5.2
SKL-016
retention-and-hook-auditor
Optional
Reader Experience
Ch. 1 friction, 100-Endings, Hook diversity
R06, R17, R18
SKL-017
writers-room-ensemble
Advanced
High-Complexity Scene
Character simulation (>=3 actors, N<=5-6)
R12 §9.1, R14 §2.2
SKL-018
series-recap-and-retcon
Advanced
Multi-Book Series
Coordinate recap (<= book/ch) + TOKI Saga
R11, R12 §8.2, R14
3. Detailed Skill Specifications (SKL-001–SKL-018)
Core Skills (MVP Mandatory — SKL-001 through SKL-012)
SKL-001: story-ideation
Purpose: Transform a raw concept into a high-originality dramatic premise, 5-element logline, causal synopsis, and genre_tradition_profile without premature worldbuilding or chapter over-specification (R01, R13 §4.2).
Trigger Conditions: User supplies a raw seed and no validated premise-contract.json exists. Excludes: character dossiers, magic rules, scene cards, prose drafting.
Inputs: raw_seed, target_words (default 80,000), optional cultural_tradition, tone_constraints.
Required Context: Static craft/constraints.yaml (if present).
Prerequisites: Workspace initialized (.harness/init.sh passed).
Procedure: (1) Generate 3–5 distinct premise candidates in unconstrained Markdown via Verbalized Sampling (1.6–2.1x diversity, R13); (2) Separate Idea, Premise, 5-element Logline (protagonist, inciting_situation, external_goal, central_obstacle, stakes), and <=600-word causal Synopsis; (3) Select genre_tradition_profile (three_act_commercial | kishotenketsu | nonlinear_literary | episodic | custom); (4) Pass-2 extract premise-contract.json (<=800 words / ~1,100 tokens).
Outputs: books/<id>/planning/premise-notes.md, books/<id>/planning/premise-contract.json, agency_alignment_pass: bool.
Artifacts Read / Modified: Reads craft/constraints.yaml; Creates/Modifies premise-notes.md, premise-contract.json.
Dependencies: Upstream: None. Downstream: SKL-002, SKL-003, SKL-004, SKL-013.
Validation Rules: scripts/validate_premise.py checks 5 non-empty logline fields, synopsis <=600 words, total <=1,100 tokens, zero leaked cast rosters.
Failure Conditions: Passive protagonist (agency_alignment_pass == false), inline JSON in Pass 1 (R13 Tam et al.), or token-budget overflow.
Evaluation Criteria: Novelty Delta explicitly separates genre contract from subversive twist (R17); causal necessity verified.
SKL-002: character-engineering
Purpose: Engineer psychologically grounded, voice-distinct characters with HEXACO/CAPS distributions, Wound/Lie/Want/Need/Truth arcs, and behavioral prohibitions (R02, R13 §4.2).
Trigger Conditions: premise-contract.json validated, or SKL-004 flags missing character motivation. Excludes: plot outlining, world-rule authoring, dialogue drafting.
Inputs: premise-contract.json, optional user character sketches, optional world-invariants.json.
Required Context: premise-contract.json, existing series/bible/characters/index.md.
Prerequisites: premise-contract.json with agency_alignment_pass == true.
Procedure: (1) Author Wound, 1-sentence Lie, Want (!= Need), Need, Truth, Arc Type (positive | negative | flat), HEXACO [mean, sd], SDT needs, Schwartz value conflict, and CAPS if-then rules (R02); (2) Specify 3–5 voice_register tags, prohibitions (R13: cuts AIGC 44.6% -> 34.7%), and 3–5 verbatim Voice Anchors; (3) Map 3–5 sparse milestone_deltas[] and SymbolicThought relationship edges; (4) Write char-<slug>.md dossiers and compact character-arc-ledger.json.
Outputs: series/bible/characters/char-<slug>.md, books/<id>/planning/character-arc-ledger.json.
Artifacts Read / Modified: Reads premise-contract.json, world-invariants.json; Writes character dossiers & ledger (or stages via .harness/proposals/ if series bible is locked).
Dependencies: Upstream: SKL-001. Co-binding: SKL-003, SKL-004. Downstream: SKL-005, SKL-006, SKL-007, SKL-009.
Validation Rules: scripts/validate_character_ledger.py + scripts/validate_kg.py verify want != need, 1-sentence Lie, unique char-* IDs/aliases, non-empty prohibitions, and SymbolicThought 7-rule relationship consistency.
Failure Conditions: want == need, duplicate IDs/aliases, embedding full dossiers in ledger (>20% bloat), or inconsistent relationship exclusivity.
Evaluation Criteria: Cross-cast voice differentiation (LIWC/register separation) and non-stereotypical CAPS behavioral triggers (R01, R02).
SKL-003: worldbuilding
Purpose: Lock speculative/setting invariants, Sanderson costs, and failure modes up front (<1,500 tokens) while externalizing encyclopedic lore into the lazy-loaded Story Bible (R07, R13 §4.2, R14).
Trigger Conditions: Post-SKL-001 setup or just-in-time scene entity creation. Excludes: beat sequencing, character psychology, prose drafting.
Inputs: premise-contract.json, optional character-arc-ledger.json, setting constraints.
Required Context: premise-contract.json, existing series/bible/index.md.
Prerequisites: premise-contract.json validated.
Procedure: (1) Apply Sanderson's Three Laws (limitations/costs > powers) and historical/socio-ecological coupling (Tilly/Pierson/Ostrom, R07); (2) Extract universal rules (rule_systems[], canon_axioms[], naming_phonology) into series/locked/world-invariants.json strictly <1,500 tokens; (3) Populate series/bible/{places,rules,objects,timeline}/ via Kahn's DAG batches (2–10, ideal 6) with just_in_time_expansion: true.
Outputs: series/locked/world-invariants.json, series/bible/** entity files.
Artifacts Read / Modified: Reads premise-contract.json; Stages/Writes world-invariants.json and series/bible/**.
Dependencies: Upstream: SKL-001. Downstream: SKL-004, SKL-005, SKL-009.
Validation Rules: scripts/check_world_budget.py (<1,500 tokens), non-empty hard_costs_and_limitations & failure_modes, CycleDetection & OneToManyConflict (R14).
Failure Conditions: Token cap breach (>=1,500 tok), costless magic/tech, bulk lore injection into scene prompts, storing plot events as static axioms.
Evaluation Criteria: 8-Auditor Phase 0 rubric (consistency=1.5, relevance=1.3, creativity=1.2, completeness=1.0, expressiveness=1.0; Top-K 70%, R14).
SKL-004: plot-architecture
Purpose: Compile a genre-parameterized macro beat spine (TP1–TP5), causal Fabula DAG (plot-graph.json), obligation ledger (obligations.json), and thick pointer-indexed scene_spec YAML cards (R05, R06, R13 §4.2).
Trigger Conditions: Upstream contracts validated (Architect mode) or mid-novel pivot from Gardener mode. Excludes: drafting prose, scripting dialogue, forcing Western 3-act templates onto kishotenketsu (R13).
Inputs: premise-contract.json, character-arc-ledger.json, world-invariants.json, target_words, author locked: true beat overrides.
Required Context: references/traditions/<profile>.md, obligations.json.
Prerequisites: SKL-001, SKL-002, SKL-003 validated (relaxed for purely introspective works).
Procedure: (1) Select tradition profile (3-Act, Freytag, Kishotenketsu, 7-Point, Save the Cat!, TRIPOD) honoring locked: true beats; (2) Build plot-graph.json DAG separating fabula_time from syuzhet_order, running Add-Plot-Bridge on isolated nuclei (R05); (3) Schedule obligations.json (<=4 active subplots/arc, ~40/60 Act II try-fail ratio, 20% twist camouflage); (4) Emit ch-XX-blueprint.md (CBN/CEN + non-repeating Hook Archetype) and sc-YY.yaml (scene_spec with Swain contract, Event-Indexing, 5-tuple Appraisal Vector, information_withheld[], craft_flags).
Outputs: beat-sheet.json, plot-graph.json, obligations.json, ch-XX-blueprint.md, sc-YY.yaml.
Artifacts Read / Modified: Reads Tier 0/1/2 contracts; Writes books/<id>/planning/** and .harness/scene_queue.json.
Dependencies: Upstream: SKL-001, SKL-002, SKL-003. Downstream: SKL-005, SKL-009, SKL-011, SKL-014.
Validation Rules: scripts/validate_plot_dag.py: acyclic fabula_time, every nucleus has causal parent/child, before_state != after_state, >=2 of 4 Scene Necessity Gates (R06), <=4 active subplots, >=2 prepaid setup nodes for high-intensity payoffs (R09), zero scripted dialogue.
Failure Conditions: Null state_delta, overriding locked: true beats, unresolved Chekhov obligations, pre-scripted prose in cards.
Evaluation Criteria: Late-stage tension preservation (TP4 post-midpoint lock, R01/R06) and causal completeness.
SKL-005: scene-writing
Purpose: Execute unified single-pass scene prose generation inside an isolated read-only-to-memory worker, fusing Swain structure, character voice, and <=2 conditional craft sheets without multi-agent stitching defects (R06, R13 §5.1, R14).
Trigger Conditions: sc-YY.yaml ready in .harness/scene_queue.json and scene_{N-1} continuity committed. Excludes: macro outlining, batch multi-scene drafting, direct canon mutation, line editing.
Inputs: sc-YY.yaml, static cached prefix (world-invariants.json + POV ~4K-char Style Anchor), POV-filtered Belief[POV] slice (<= T_scene), 5–10 chrono-sorted RAG chunks, trailing 300+ words / [2, k-1] ReIO-Input, ephemeral intra-chapter scratchpad.
Required Context: Bounded Tier 0 Working Context (<=32K–64K tokens) + ~80-token user-turn identity A-anchor (R02).
Prerequisites: Validated sc-YY.yaml and committed prior continuity state (Architect mode) or premise/world seed (Gardener mode).
Procedure: (1) Hydrate Tier 0 context and conditionally load <=2 reference sheets (<=1,500 tokens total) from SKL-006 / SKL-007 based on craft_flags; (2) Optionally run ephemeral Performance beat-option sketch (discarded pre-draft); (3) Draft complete unconstrained Markdown prose (Part 0) in one uninterrupted pass (Hook-Orient-Connect <150 words, Time/Space anchor in first 2 sentences, no exposition blocks >120 words); (4) Append ephemeral scene delta to intra-chapter scratchpad; (5) Run scripts/check_scene_card_compliance.py.
Outputs: books/<id>/drafts/ch-XX/sc-YY.md + NL-to-Format extracted Part 1 Pydantic SceneDelta.v1.
Artifacts Read / Modified: Reads Tier 0/1/2/3b; Writes ONLY books/<id>/drafts/ch-XX/sc-YY.md and ephemeral scratchpad.
Dependencies: Upstream: SKL-004, SKL-009; Conditional sheets: SKL-006, SKL-007. Downstream: SKL-008, SKL-009.
Validation Rules: check_scene_card_compliance.py (--mode architect|gardener): word count within ±15% of budget, all active_entity_ids[] present, zero leakage of information_withheld[], POV/tense match.
Failure Conditions: Breaching <=3-module / <=1,500-token cap, omniscient Belief[POV] leak, splitting into sequential Dialogue/Emotion passes, or inline persistent memory writes.
Evaluation Criteria: Swain value shift realized, prose-mode mix aligned with scene archetype (R06), zero AI slop clusters.
SKL-006: dialogue-subtext
Purpose: Engineer subtextual, voice-differentiated, action-interleaved spoken exchanges via Stylized Fluency with Gated Non-Fluency, CAT accommodation, and Egocentric Context Projection (R04, R13 §5.1).
Trigger Conditions: Conditionally injected into SKL-005 when craft_flags.dialogue_dominant == true (references/dialogue-subtext.md, <=750 tok), or run standalone in audit mode. Excludes: standalone decoupled dialogue rewriting detached from physical beats.
Inputs: sc-YY.yaml, speaker voice_register, prohibitions, CAT policy, and per-speaker Belief[char].
Required Context: Active speakers' Voice Anchors and Sequence/Commitment Stack (open QUDs, adjacency pairs).
Prerequisites: Speaker IDs registered in character-arc-ledger.json.
Procedure: (1) Displace conflicting speaker wants onto a surface topic (said / unsaid / unsayable); (2) Gate -- to emic status interrupts, ... to deception/hesitation, and allow ostensive silence (action) + [thought] with empty speech (R04); (3) Space said/asked tags ~1 per 3–4 lines, replacing -ly adverbs with proxemic action beats; (4) Enforce per-speaker Belief[char] boundaries.
Outputs: Inline dialogue (injection mode) or dialogue-audit.json (audit mode).
Artifacts Read / Modified: Reads character sheets & draft; Writes dialogue-audit.json (audit mode only).
Dependencies: Upstream: SKL-002, SKL-009. Composed into: SKL-005, SKL-012.
Validation Rules: scripts/lint_dialogue_tags.py checks -ly adverb density, tag spacing, speaker attribution, and turn-echoing (ECP).
Failure Conditions: On-the-nose exposition ("As you know, Bob"), homogenized voices, partner echoing, or decoupled sequential execution.
Evaluation Criteria: Subtext displacement ratio, voice separation across speakers, absence of 75.14% stock-phrase templates (R04).
SKL-007: emotional-storytelling
Purpose: Dramatize emotion through POV-filtered sensory-injury ledgers, objective correlatives, Leerstellen understatement, and calibrated valence/arousal arcs (R03, R09, R13 §5.1).
Trigger Conditions: Conditionally injected into SKL-005 when craft_flags.high_emotion == true (references/sensory-emotion.md, <=750 tok), or run in audit mode on flat climaxes. Excludes: altering plot structure or melodramatizing low-stakes transitions.
Inputs: sc-YY.yaml (appraisal_vector), POV wound/lie, setting sensory anchors.
Required Context: appraisal_vector + prior scene arousal state (Excitation Transfer window, R09).
Prerequisites: pov_character and appraisal_vector defined in sc-YY.yaml.
Procedure: (1) Ground emotion in concrete physical/sensory action and behavioral displacement (Eliot's objective correlative, R03); (2) Purge stock clichés ("heart pounded", mood-adjective dumps); (3) Calibrate Gardner's 5-level psychic distance and selective syntactic foregrounding for peak beats (R03, R09); (4) Verify prepaid_setup_nodes >= 2 for high-intensity payoffs.
Outputs: Inline dramatized prose (injection mode) or emotion-audit.json (audit mode).
Artifacts Read / Modified: Reads sc-YY.yaml & draft; Writes emotion-audit.json (audit mode only).
Dependencies: Upstream: SKL-002, SKL-004. Composed into: SKL-005, SKL-012.
Validation Rules: scripts/check_emotion_tells.py flags abstract mood-label clusters, filter-verb spikes, and stock clichés.
Failure Conditions: Explaining emotion explicitly (closing Leerstellen), unearned melodrama (<2 setup nodes), or breaching <=1,500-token cap.
Evaluation Criteria: NRC-VAD arousal/valence-span variance, concreteness score, Aesthemos mixed-affect alignment (R09, R17).
SKL-008: prose-composition
Purpose: Execute at most one targeted post-draft micro-craft pass to fix pathological POV filter verbs, DLT center-embedded syntax stalls, echoes, and AI-tell clutter using MUSE masterwork P90 thresholds (R03, R13 §5.1).
Trigger Conditions: Immediately post-SKL-005 when revision_round == 0. Excludes: altering plot outcomes, adding characters, sanitizing intentional dialect/FID, or running >1 pass.
Inputs: Raw books/<id>/drafts/ch-XX/sc-YY.md, sc-YY.yaml, craft/voice-profile.json, assets/masterwork-thresholds.json.
Required Context: Active scene draft + voice-profile.json + P90 linter JSON output.
Prerequisites: Completed SKL-005 draft; revision_round == 0.
Procedure: (1) Run scripts/run_p90_prose_linter.py (20 AI-pattern families calibrated to P90 of 31 masterworks = 23% alert rate, exempting quoted dialogue dashes, R13); (2) Triage hits into protected (skip), legal-but-optional (log), and pathological (unintended filter verbs, center-embedded DLT spikes, close echoes, tense drift); (3) Patch ONLY pathological hits in a single pass while keeping <=4 active StyleRemix axes (R03).
Outputs: Polished books/<id>/drafts/ch-XX/sc-YY.md, style-delta.json.
Artifacts Read / Modified: Reads/Modifies books/<id>/drafts/ch-XX/sc-YY.md; Writes style-delta.json.
Dependencies: Upstream: SKL-005. Downstream: SKL-009, SKL-010.
Validation Rules: BookNLP event invariance check, word-count delta within ±10%, pathological_count == 0, stylometric drift |d| <= 0.5 on protected author markers (R16).
Failure Conditions: Fabula drift, sanitizing FID/dialect, >1 polish loop, or naive 0-violation linter rules (96% false positives, R13).
Evaluation Criteria: Zero pathological P90 hits, preserved authorial rhythm and end-weight convergence (R03).
SKL-009: continuity-management
Purpose: Synchronize evolving world and 3-plane epistemic state via a 4-Step Read-Before-Write Grapher, preventing mid-book continuity collapse while separating genuine canon errors from character deception and FID (R10, R11, R13 §5.1).
Trigger Conditions: Post-write after SKL-005/SKL-008/SKL-011, pre-write for context hydration, and on retcon_supersede events. Excludes: rewriting prose or rejecting focalized lies as canon bugs.
Inputs: Draft scene, sc-YY.yaml, SceneDelta.v1, .index/workspace.sqlite / story_bible_kg, world-invariants.json.
Required Context: Isolated <1k–2k token slice (T <= 0.1): Canonical-entity block (Remember Me), open obligations.json, 1-hop neighborhood.
Prerequisites: Story Bible initialized; persistent booknlp_mcp pre-tagger (or regex/NER fallback) available.
Procedure: (1) Pre-tag aliases, quotes, realis/irrealis via BookNLP paired with pov_character_id gating (routes unquoted FID to Layer B, R13); (2) Read-Before-Write lock querying existing entity IDs, bitemporal state (story_valid <= T_scene), and open obligations; (3) Classify deltas via 3-Way Gate: Valid Temporal Transition (set story_valid_to, assert new fact), Epistemic/Deception/FID (commit to Belief[char] as believes_false | asserts_falsely), or Canon Error (reject commit per STORM, emit ConStory-Checker report); (4) Stage validated deltas as .harness/proposals/prop-<scene>.md (running --dry-run before --apply, exit 3 on conflict).
Outputs: .harness/proposals/prop-<scene>.md, canon-report.json, updated bitemporal index post-HITL.
Artifacts Read / Modified: Reads drafts/, series/bible/, .index/; Writes ONLY .harness/proposals/ and canon-report.json (never mutates series/bible/ directly).
Dependencies: Upstream: SKL-002, SKL-003, SKL-005, SKL-008. Downstream: SKL-005 (hydration), SKL-010, SKL-011, SKL-012.
Validation Rules: scripts/reconcile_story_bible.py --dry-run: zero duplicate entity IDs, verbatim source_chunk_id grounding, CycleDetection, OneToManyConflict, DOME 5-rule conflict check, terminal-window 10K CED <= 2.5.
Failure Conditions: Silent Tier 1 overwrite, flagging character lies/FID as canon bugs, dropping split-evidence claims, or unbounded history dumps.
Evaluation Criteria: Instance CED <= 2.5 per 10K words (<= 0.5 aspirational), 0% omniscient epistemic leaks, >=96% Key-Item FSM accuracy (R10).
SKL-010: manuscript-evaluation
Purpose: Conduct a strictly read-only, metadata-blinded whole-manuscript/act diagnostic emitting a prioritized editorial-roadmap.json and manuscript-eval.md (R13 §6.1, R15, R16).
Trigger Conditions: Completed act or full draft prior to editing. Excludes: modifying any manuscript or bible file, line editing, copyediting.
Inputs: Full draft (books/<id>/drafts/ or raw/), beat-sheet.json, character-arc-ledger.json, world-invariants.json, obligations.json.
Required Context: Isolated read-only evaluator context with metadata stripped (no author name, draft number, or timestamps, R16).
Prerequisites: >=1 completed act/manuscript.
Procedure: (1) Run deterministic scripts/extract_manuscript_telemetry.py (BookNLP metrics, 10K terminal-window ConStory-Checker CED, 100-Endings tension probes, Reagan 6-arc sentiment, StyleDistance anti-flattening canary, P90 slop stats); (2) Score via WritingBench dynamic 5-criterion rubric (repeated before/after text, preemptive bias inoculation, R15) calibrated to target reader epistemology (Cluster 0 Commercial vs. Cluster 1 Literary); (3) Map symptoms to structural root_cause_ids (R16); (4) Emit manuscript-eval.md and editorial-roadmap.json ranked P0–P3.
Outputs: books/<id>/planning/manuscript-eval.md, books/<id>/planning/editorial-roadmap.json, .harness/editorial_issues.jsonl.
Artifacts Read / Modified: Strictly Read-Only on prose & canon; Writes evaluation reports & issue tracker entries.
Dependencies: Upstream: SKL-005, SKL-009. Downstream: SKL-011.
Validation Rules: scripts/verify_zero_diff.py confirms 0 bytes modified in drafts/, raw/, series/bible/; every EditorialIssue cites target_nodes and root_cause_id.
Failure Conditions: Mutating prose/canon, using uncalibrated 1–5 Likert ceiling scores or static EQ-Bench rubrics, leaking metadata, omitting scene_id targets.
Evaluation Criteria: Structure-Grounded Actionability (R16), zero-diff compliance, calibrated telemetry grounding.
SKL-011: developmental-editing
Purpose: Execute bounded Regime A macro-structural surgery (reorder, merge, cut, re-anchor scenes/stakes/arcs) to resolve P1 must structural root causes before locking STRUCTURAL_FREEZE (R13 §6.1, R16 §6).
Trigger Conditions: editorial-roadmap.json flags P1 macro issues or SKL-012 emits developmental-escalation.json. Excludes: sentence-level rhythm polish, copyediting, proofreading, touching sound scenes.
Inputs: editorial-roadmap.json, affected drafts/ scenes, plot-graph.json, beat-sheet.json, sc-YY.yaml, character-arc-ledger.json.
Required Context: Affected act/chapter slice + decision_log.jsonl (anti-oscillation).
Prerequisites: editorial-roadmap.json present; regime_a_pass < 3.
Procedure: (1) Run on isolated Git branch pass/01-dev (or pass/02-scene); (2) Emit Tier 1 symbolic AST RevisionProposal (MOVE_SCENE, MERGE_SCENES, DELETE_SCENE, SPLIT_CHAPTER) + localized prefix-preserving patches honoring locked: true beats and archiving cuts in .harness/cuts_archive.md; (3) Re-sync SKL-009 (retcon_supersede if canon changed); (4) Run isolated blind A/B evaluation (pre_edit vs. post_edit, position-swapped, cross-family judge; advisory in Literary/Gardener modes); (5) Upon Tier 2 HITL approval, emit structural-signoff.json (structure_locked: true + SHA-256 scene hashes).
Outputs: Revised scenes/plans, KG proposal diff, books/<id>/planning/structural-signoff.json.
Artifacts Read / Modified: Reads roadmap & plans; Modifies targeted drafts/ & planning/ on dev branch; Writes structural-signoff.json.
Dependencies: Upstream: SKL-010, SKL-009. Downstream: SKL-012 (gated by structure_locked: true).
Validation Rules: scripts/check_dev_scope_diff.py (untouched scenes unmodified, stet_lock == 0 violations), KG causality valid, regime_a_pass <= 3.
Failure Conditions: Line-polishing untouched scenes, circular self-grading, ignoring decision_log.jsonl (A -> B -> A oscillation), exceeding 3 passes.
Evaluation Criteria: All P1 must issues verified closed; blind A/B non-regression; human STRUCTURAL_FREEZE sign-off.
SKL-012: line-editing
Purpose: Refine sentence-level voice, cadence, POV psychic distance, and LAMP AI idiosyncrasies post-STRUCTURAL_FREEZE via minimal SEARCH/REPLACE variants without altering fabula or normalizing voice (R03, R13 §6.1, R16).
Trigger Conditions: structural-signoff.json has structure_locked == true and valid scene hashes. Excludes: plot restructuring, scene reordering, copyediting, proofreading.
Inputs: Locked drafts/ scenes, structural-signoff.json, craft/voice-profile.json, craft/style-sheet.md, P90 linter telemetry.
Required Context: Single scene/chapter slice (1.5k–2.5k tok) + voice-profile.json + stet_lock spans.
Prerequisites: structure_locked == true; regime_b_pass < 3.
Procedure: (1) Run on Git branch pass/03-line; run P90 linter + LAMP 7-idiosyncrasy detector; (2) If a causal/continuity defect surfaces, HALT and emit developmental-escalation.json to reopen Regime A; (3) Emit Tier 2 RevisionProposal with 2–3 bounded SEARCH/REPLACE variants scoped to paragraph AST IDs (never full-passage rewrites), capping margin notes at ~1–2/page; (4) Run GATE-LINE-03 (7-item epistemic commitment checklist, stylometric drift |d| <= 0.5, max_churn_ratio <= 0.15, BookNLP event-diff advisory hook, RHDA verbosity non-inflation); (5) Stop when normalized edit distance & word-count delta < epsilon ([0.02, 0.03]) or pass == 3.
Outputs: Line-edited drafts/ scenes (post-approval), style-delta.json, conditional developmental-escalation.json.
Artifacts Read / Modified: Reads structural-signoff.json, voice-profile.json; Proposes/Applies bounded diffs on pass/03-line.
Dependencies: Upstream: SKL-011, SKL-006, SKL-007. Escalation: SKL-011 + SKL-009. Downstream: SKL-015.
Validation Rules: GATE-LINE-03: patch_apply_clean == true, stet_lock_violations == 0, style_sheet_violations == 0, max_churn_ratio <= 0.15, |d| <= 0.5 on protected markers, 7-item commitment checklist pass.
Failure Conditions: Running with structure_locked == false, voice erasure (|d| > 0.5), epistemic drift (e.g., "often" -> "always"), unflagged event mutation, suppressing causal escalations.
Evaluation Criteria: Pathological P90 & LAMP defects eliminated while authorial voice markers remain within baseline tolerance.


Optional / Domain-Specialized Skills (SKL-013 through SKL-016)
SKL-013: genre-positioning-and-tropes
Purpose: Generate a market-grounded positioning-brief.json (BISAC/retail taxonomy, 7 backend keywords, 0.2s mobile cover contract, 4-layer 150–170w blurb, 2-axis comp matrix) and Trope-Inversion Matrix separating fresh premise hooks from Phase 2 BookTok saturation (R08, R17 §9).
Trigger Conditions: Commercial positioning requested at concept or pre-launch stage. Excludes: outputting binary "bestseller probability" scores (R17).
Inputs: premise-contract.json, target reader persona (Voracious Binger | Print Collector | Audio Commuter | Slow-Track Literary), genre contract profile.
Required Context: 3-Layer Trope KB (references/trope-kb/), genre obligatory-scene checklist (R08).
Prerequisites: SKL-001 complete.
Procedure: (1) Map dominant External Spine (~70%) + orthogonal hybrid contract (100% fulfillment, R08); (2) Run Trope-Inversion Matrix emitting explicit novelty_delta; (3) Compile craft/positioning-brief.json (4-layer 150–170w blurb, zero jargon, 3 subject + 3 style comps from last 3–5 years, cover visual contract); (4) Audit beat-sheet.json for 100% obligatory-scene coverage (e.g., Romance HEA/HFN, Mystery fair-play clues).
Outputs: craft/positioning-brief.json, genre-contract-audit.json.
Artifacts Read / Modified: Reads premise-contract.json, beat-sheet.json; Writes craft/positioning-brief.json.
Dependencies: Upstream: SKL-001, SKL-004. Downstream: SKL-010, SKL-016.
Validation Rules: Blurb word count 150–170 words, hook 12–24 words, novelty_delta non-empty, 0 bestseller-probability claims, 100% obligatory beats mapped.
Failure Conditions: Binary bestseller score output, jargon-heavy blurb, unannounced terminal genre-contract breach.
Evaluation Criteria: Persona alignment and obligatory-scene completeness (R08, R17).
SKL-014: epistemic-syuzhet-scheduler
Purpose: Decouple fabula_time from syuzhet_order for nonlinear fiction, multi-POV timelines, and fair-play mysteries, eliminating LLM chronological reversion ($\tau \approx +0.97$) and premature spoiler leaks (R05 §5.2, R08, R10 §5).
Trigger Conditions: Novel uses nonlinear structure, flashbacks, unreliable narration, or fair-play mystery clue gating. Excludes: modifying causal fabula events.
Inputs: plot-graph.json, obligations.json, Belief[char] ledger.
Required Context: Full plot-graph.json + Syuzhet_Revealed disclosure schedule.
Prerequisites: SKL-004 plot-graph.json validated.
Procedure: (1) Assign syuzhet_order preserving within-scene chronological flow (0% within-scene inversion, nonlinear jumps strictly between scenes, R10 Raiyan et al.); (2) Enforce fair-play clue visibility (FP_S >= 1/L, R08) and withheld_in_syuzhet masks; (3) Verify every scene's focalizer_pov strictly accesses Belief[POV] at fabula_time <= T_scene.
Outputs: Updated plot-graph.json (syuzhet_order), syuzhet-disclosure-matrix.json.
Artifacts Read / Modified: Reads/Modifies plot-graph.json; Writes syuzhet-disclosure-matrix.json.
Dependencies: Upstream: SKL-004. Downstream: SKL-005, SKL-009.
Validation Rules: 0/48-style zero premature disclosures (R05), 0% within-scene temporal inversion, fair-play clue visibility check.
Failure Conditions: Premature reveal of withheld_in_syuzhet facts, chronological reversion on nonlinear brief, unsolvable mystery clues.
Evaluation Criteria: Zero spoiler leaks and preserved reader comprehension (R05: 72% human preference for story-graph nonlinear control).
SKL-015: copyediting-and-proofreading
Purpose: Execute Regime B final mechanical passes (Copyediting on pass/04-copy and Proofreading on pass/05-proof) enforcing the descriptive craft/style-sheet.md, FActScore expository grounding, and MVES regression checks (R16 §2.2, §5.2).
Trigger Conditions: SKL-012 Line Editing converged and approved. Excludes: structural changes, voice/cadence rewriting, overriding intentional dialect in style-sheet.md.
Inputs: Line-edited drafts/, craft/style-sheet.md, series/bible/, locked V_line baseline.
Required Context: Scene/chapter slice + descriptive style-sheet.md (dialect exceptions, hyphenation, spelling).
Prerequisites: SKL-012 signed off.
Procedure: (1) Separate silent mechanical fixes (thegrey -> the grey) from tracked style-sheet consistency proposals; (2) Run FActScore / SummaC strictly on tagged expository/world-rule assertions (never on fictional dialogue/narration, R16 §5.1); (3) Run Proofreading read-only diff against V_copyedit + MVES regression check; (4) Verify convergence (epsilon in [0.02, 0.03]).
Outputs: Copyedited/proofread manuscript ready for drafts/ -> raw/ promotion and outputs/ export.
Artifacts Read / Modified: Reads style-sheet.md, drafts/; Modifies drafts/ on pass/04-copy & pass/05-proof.
Dependencies: Upstream: SKL-012. Downstream: Final Release Gate (QA Agent).
Validation Rules: 0 style-sheet violations, 0 unrequested prose rewrites in proofreading, 0 stet_lock violations, MVES pass.
Failure Conditions: Rewriting character voice/dialogue during copyediting, applying SummaC NLI to non-expository fiction, unrequested stylistic churn.
Evaluation Criteria: Zero typographical/consistency errors, 100% style-sheet compliance.
SKL-016: retention-and-hook-auditor
Purpose: Audit early-funnel DNF friction (front-matter latency, Ch. 1→2 drop-off), chapter-ending Hook Archetype diversity, cliffhanger fatigue, and series read-through readiness (R06, R17 §3, R18).
Trigger Conditions: Pre-draft chapter blueprint audit, post-Ch. 1–3 milestone, or serial/web-novel release prep. Excludes: forcing mechanical cliffhangers on every chapter (R18 Wirz et al. cliffhanger paradox).
Inputs: ch-XX-blueprint.md, Chapters 1–3 drafts, obligations.json, target platform (Print/Ebook | KU | Web Serial).
Required Context: Target reader persona + 5 Non-Artificial Hook Archetypes (R06).
Prerequisites: >=1 drafted chapter or chapter blueprint.
Procedure: (1) Audit Ch. 1 opening <150-word Hook-Orient-Connect and flag front-matter/prologue friction (R17: books peaking in front matter collapse); (2) Run adapted 100-Endings continuation forecasting (5–10 checkpoints/ch, flag no-rate < 0.45, R06); (3) Check Hook Archetype rotation (zero consecutive duplicates) and verify local erotetic closure + forward macro-question pairing (R18); (4) For web serials, check 6+ advance-chapter episodic payoff cadence (R17).
Outputs: retention-audit.json with scene-linked flags and authorial override controls.
Artifacts Read / Modified: Read-only on prose/blueprints; Writes retention-audit.json.
Dependencies: Upstream: SKL-004, SKL-005. Downstream: SKL-010, SKL-011.
Validation Rules: Zero consecutive duplicate hook archetypes; Ch. 1 orient/hook <150 words; explicit authorial override flag for intentional slow-track literary pacing (R17).
Failure Conditions: Prescribing mechanical cliffhangers on every chapter, penalizing intentional slow-track literary openings without override.
Evaluation Criteria: Early-funnel clarity, sustained late-stage no-rate (>=0.45), balanced micro-closure + macro-curiosity (R18).


Advanced Skills (Scale & Multi-Book — SKL-017 through SKL-018)
SKL-017: writers-room-ensemble
Purpose: Execute character-grounded multi-actor proposal simulation for high-complexity ensemble scenes (>=3 active characters with conflicting agendas), mitigating homogenization while capping token overhead (R12 §9.1, R14 §2.2).
Trigger Conditions: Explicitly flagged complexity: ensemble (>=3 characters) in sc-YY.yaml; NEVER used as default for routine 1–2 character scenes (R12: ~10x cost).
Inputs: sc-YY.yaml, per-character Belief[char] + CAPS rules, Tier 2 3K-token projection.
Required Context: Egocentric Context Projection (ECP) per actor (SELF vs. PARTNER, R04: cuts echoing 82% -> 0%).
Prerequisites: complexity: ensemble set; N <= 5–6 actors (R14).
Procedure: (1) Spawn isolated Character Specialist workers (efficient 30B/LoRA, T = 0.2–0.4, 2k–3k tok) emitting typed CharacterProposal.v1 actions/dialogue intentions; (2) Chief Author enforces k >= 15 stall and 7-day/~4h simulation caps; (3) Pass winning proposals to single-writer SKL-005 (Scene Writer) to draft unified prose.
Outputs: ensemble-proposals.json consumed by SKL-005.
Artifacts Read / Modified: Read-only on bible/plans; Writes ephemeral ensemble-proposals.json.
Dependencies: Upstream: SKL-002, SKL-004, SKL-009. Downstream: SKL-005.
Validation Rules: N <= 6 concurrent actors, zero cross-actor Belief leakage, strict single-writer prose handoff.
Failure Conditions: Unmediated peer-to-peer prose writing, N > 6 thrashing, invoking on routine non-ensemble scenes.
Evaluation Criteria: Distinct character agency and zero partner echoing (R04, R14).
SKL-018: series-recap-and-retcon
Purpose: Generate deterministic spoiler-free cross-book recap packets (book-XX-recap.md) and execute non-destructive bitemporal retcons (TOKI tombstoning + CAUSEWAY/SagaLLM dirty-chapter blast-radius queues) across multi-book series (R11 §5.3, R12 §8.2, R14 §5.3).
Trigger Conditions: Starting book-(N+1) in a series, or Human Author issues a Level-1 Explicit Retcon affecting committed Tier 1/3b canon.
Inputs: Target coordinate (book-XX, ch-YY), retcon specification, .index/workspace.sqlite / Tier 1 TKG (S_A / S_O / S_D).
Required Context: Coordinate-filtered bitemporal state + recursive CTE dependency graph.
Prerequisites: >=1 completed book or committed canon fact.
Procedure: (1) Recap Mode: Query bitemporal_facts strictly <= (book-XX, ch-YY) + open obligations.json -> compile books/book-XX/outputs/book-XX-recap.md; (2) Retcon Mode: Tombstone old fact (tx_recorded_to = NOW()), never delete history (R10: destructive updates drop historical accuracy 1.00 -> 0.42); compute blast-radius BFS over dependency_edges / S_D (R10 PACMI); emit dirty-chapter queue and request Tier 2 HITL authorization before Saga compensation (C_n ... C_1).
Outputs: book-XX-recap.md or retcon-blast-radius.json + .harness/proposals/retcon-<id>.md.
Artifacts Read / Modified: Reads all tiers; Stages retcon proposals & dirty-chapter queue (mutates canon only post-HITL).
Dependencies: Upstream: SKL-009. Downstream: SKL-004, SKL-011.
Validation Rules: Zero future-book spoilers in recap (story_valid <= T_target), 100% BFS affected-node recall, non-destructive tx_recorded_to audit trail.
Failure Conditions: Destructive overwrite of historical facts, leaking Book N+1 events into Book N recap, skipping Tier 2 HITL before Saga rollback.
Evaluation Criteria: Complete blast-radius identification and preserved historical provenance (R10, R11, R12).
4. Skill Composition, Routing & Execution Governance (R13 §2, §7.4)
Skill Discovery & Tiered Routing:
Tier 1 (N <= 25 skills — Default MVP with 18 skills): Deterministic lifecycle-stage pre-filter + L1 YAML metadata (~1,200–2,500 startup tokens) with Skill++ negative exclusions.
Tier 2 (N = 12–200 custom/genre extensions): SSL-indexed bi-encoder (top-k <= 10) + listwise LLM reranking (~1,160 task tokens).
Tier 3 (N > 200 studio libraries): Full-body retrieve-and-rerank (SkillRouter).
Dependency Resolution & Execution Order: Resolved via flat depth-1 DAGs orchestrated by the Chief Author / Macro-SOP state machine across three mode-conditioned strategies (R13 §7.4):
Architect / Greenfield: SKL-001 -> (SKL-002 || SKL-003 || SKL-013) -> SKL-004 (+SKL-014) -> [Per-Scene: SKL-005 (+SKL-006/007 refs, optional SKL-017) -> SKL-008 -> SKL-009] -> SKL-010 (+SKL-016) -> SKL-011 -> STRUCTURAL_FREEZE -> SKL-012 -> SKL-015.
Gardener / Discovery: SKL-001 + SKL-003 (invariants only) + SKL-002 (seed) -> [Per-Scene: SKL-005 (--mode gardener) -> retroactive SKL-009 -> advisory SKL-004/016 probes] -> Deferred Editorial.
Editorial / Revision-Only: Bootstrap KG (BookNLP + SKL-009) -> SKL-010 -> SKL-011 -> STRUCTURAL_FREEZE -> SKL-012 -> SKL-015.
Parallelization & Conflict Handling: Safe parallelism is restricted to decoupled DAG tasks (SKL-002 || SKL-003, Kahn's worldbuilding batches 2–10, read-only parallel critics in SKL-010, and Phase 0 8-Auditor panels). Coupled scene drafting and canon commits execute strictly sequentially under single-writer locks. Any conflicting skill outputs are adjudicated by the Three-Layer Conflict-Avoidance Stack: (1) Structural Stage Isolation, (2) Advisory Skill++ Exclusions, (3) Runtime Schema/Validator Locks + Tier 2 HITL.
