"""The 12 canonical JSON Schemas (Draft 2020-12) from PRD DATA-003 §1.

Kept as data so `init` can write them into .schemas/ and the linter
can validate against exactly the files in the workspace (falling back
to these built-ins when a workspace copy is missing).
"""
from __future__ import annotations

DRAFT = "https://json-schema.org/draft/2020-12/schema"
ID_RE = r"^[a-z]+-[a-z0-9]+(-[a-z0-9]+)*$"
COORD_RE = r"^book-\d{2}(/ch-\d{2}(/sc-\d{2}(-[a-z0-9-]+)?)?)?$"


def _s(title: str, properties: dict, required: list[str]) -> dict:
    return {
        "$schema": DRAFT,
        "$id": f"https://plotloom.local/schemas/{title}.schema.json",
        "title": title,
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": True,
    }


_STR = {"type": "string", "minLength": 1}
_ID = {"type": "string", "pattern": ID_RE}
_COORD = {"type": "string", "pattern": COORD_RE}
_STR_LIST = {"type": "array", "items": {"type": "string"}}

BEAT_KINDS = (
    "baseline", "attachment", "inciting", "escalation",
    "aftermath", "climax", "resolution", "other",
)
_BEAT_KIND = {"enum": list(BEAT_KINDS)}
_OPENING_WAIVER = {
    "type": "object",
    "description": "Explicit author choice to waive the opening grounding "
                   "contract; never the agent's convenience.",
    "properties": {"approved_by": _STR, "reason": _STR},
    "required": ["approved_by", "reason"],
}

SCHEMAS: dict[str, dict] = {
    "base-frontmatter": _s(
        "base-frontmatter",
        {
            "id": _ID,
            "type": {"enum": ["character", "place", "rule", "object", "thread",
                              "timeline", "scene", "chapter", "premise", "note"]},
            "status": {"enum": ["locked", "canon", "planned", "draft", "accepted"]},
            "book_scope": {"type": "string"},
            "chapter_scope": {"type": "string", "pattern": r"^ch-\d{2}$"},
            "verified": {"type": "string"},
            "sources": {"type": "array", "items": {"type": "object",
                        "properties": {"ref": _STR, "note": {"type": "string"}},
                        "required": ["ref"]}},
        },
        ["id", "type", "status"],
    ),
    "premise-contract": _s(
        "premise-contract",
        {
            "id": _ID, "logline": _STR, "genre": _STR,
            "protagonist_id": _ID, "central_conflict": _STR,
            "theme": _STR, "target_words": {"type": "integer", "minimum": 1},
            "pov": {"enum": ["first", "third-limited", "third-omniscient", "multiple"]},
            "tense": {"enum": ["past", "present"]},
            "ending_type": {"enum": ["happy", "tragic", "bittersweet", "open", "twist"]},
            "non_goals": _STR_LIST,
        },
        ["id", "logline", "genre", "protagonist_id", "central_conflict", "target_words"],
    ),
    "character": _s(
        "character",
        {
            "id": _ID, "type": {"const": "character"},
            "status": {"enum": ["locked", "canon", "planned", "draft"]},
            "psych_engine": {
                "type": "object",
                "properties": {
                    "arc_type": {"enum": ["positive", "negative", "flat", "corruption", "disillusionment"]},
                    "wound": _STR, "lie": _STR, "want": _STR, "need": _STR,
                    "hexaco_dist": {"type": "object"},
                    "caps_rules": {"type": "array", "items": {"type": "object",
                                   "properties": {"if": _STR, "then": _STR},
                                   "required": ["if", "then"]}},
                    "voice_register": _STR_LIST, "prohibitions": _STR_LIST,
                },
                "required": ["arc_type", "wound", "lie", "want", "need"],
            },
            "state_deltas": {"type": "array"},
            "epistemic_ledger": {"type": "array", "items": {"type": "object",
                "properties": {
                    "fact_id": _ID,
                    "status": {"enum": ["knows", "believes_false", "suspects", "unaware"]},
                    "learned_at": _COORD, "source": _STR},
                "required": ["fact_id", "status"]}},
        },
        ["id", "type", "status", "psych_engine"],
    ),
    "world-invariants": _s(
        "world-invariants",
        {
            "id": _ID,
            "invariants": {"type": "array", "minItems": 1, "items": {"type": "object",
                "properties": {"id": _ID, "rule": _STR, "cost": _STR,
                               "failure_mode": _STR},
                "required": ["id", "rule"]}},
        },
        ["id", "invariants"],
    ),
    "plot-graph": _s(
        "plot-graph",
        {
            "id": _ID,
            "opening_waiver": _OPENING_WAIVER,
            "nodes": {"type": "array", "items": {"type": "object",
                "properties": {"id": _ID, "kind": _BEAT_KIND, "fabula_time": {"type": "number"},
                               "syuzhet_order": {"type": "integer", "minimum": 0},
                               "causal_parents": {"type": "array", "items": _ID}},
                "required": ["id", "kind", "fabula_time", "syuzhet_order"]}},
        },
        ["id", "nodes"],
    ),
    "scene-spec": _s(
        "scene-spec",
        {
            "id": _ID, "coordinate": _COORD, "pov_character_id": _ID,
            "beat_type": _BEAT_KIND,
            "opening_waiver": _OPENING_WAIVER,
            "goal": _STR, "conflict": _STR, "outcome": _STR,
            "target_words": {"type": "integer", "minimum": 1},
            "story_end": {"type": "boolean"},
            "creative_direction": _STR,
            "context_query": _STR,
            "context_tokens": {"type": "integer", "minimum": 1},
            "physical_sequence": {"type": "object",
                "required": ["entry", "steps", "exit"],
                "properties": {
                    "entry": {"type": "object", "additionalProperties": _STR},
                    "steps": {"type": "array", "minItems": 1, "items": {
                        "type": "object", "required": ["action", "sets"],
                        "properties": {"action": _STR,
                                       "requires": {"type": "object", "additionalProperties": _STR},
                                       "preserves": {"type": "array", "uniqueItems": True,
                                                     "items": _STR},
                                       "sets": {"type": "object", "additionalProperties": _STR}}}},
                    "exit": {"type": "object", "additionalProperties": _STR}}},
            "value_shift": {"type": "object", "required": ["before", "after"],
                            "properties": {"before": _STR, "after": _STR}},
            "performance": {"type": "array", "items": {
                "type": "object", "required": ["character", "tactic"],
                "properties": {"character": _STR, "aim": _STR, "tactic": _STR,
                               "pressure": _STR, "response": _STR}}},

            "reader_effect": {"type": "object", "properties": {
                "entering": _STR, "leaving": _STR, "carry_forward": _STR}},
            "craft_flags": {"type": "object", "properties": {
                "dialogue_dominant": {"type": "boolean"},
                "high_emotion": {"type": "boolean"},
                "serial": {"type": "boolean"}}},
            "withheld_fact_ids": {"type": "array", "items": _ID},
            "exit_state_updates": {"type": "array"},
        },
        ["id", "coordinate", "pov_character_id", "beat_type", "goal", "conflict", "outcome"],
    ),
    "obligations": _s(
        "obligations",
        {
            "id": _ID,
            "obligations": {"type": "array", "items": {"type": "object",
                "properties": {
                    "id": _ID,
                    "kind": {"enum": ["chekhov_prop", "foreshadow_clue", "promise", "subplot"]},
                    "status": {"enum": ["candidate", "accepted", "bound", "retired"]},
                    "setup_at": _COORD, "target_payoff_window": _STR,
                    "camouflage_function": _STR},
                "required": ["id", "kind", "status"]}},
        },
        ["id", "obligations"],
    ),
    "state-ledger": _s(
        "state-ledger",
        {
            "id": _ID,
            "facts": {"type": "array", "items": {"type": "object",
                "properties": {
                    "fact_id": _ID, "statement": _STR,
                    "story_valid_from": _COORD, "story_valid_to": {"type": ["string", "null"]},
                    "tx_recorded_from": _STR, "tx_recorded_to": {"type": ["string", "null"]},
                    "source_chunk_id": _STR},
                "required": ["fact_id", "statement", "story_valid_from", "source_chunk_id"]}},
            "beliefs": {"type": "array", "items": {"type": "object",
                "properties": {
                    "char_id": _ID, "fact_id": _ID,
                    "status": {"enum": ["knows", "believes_false", "suspects", "unaware"]},
                    "learned_at": _COORD, "source_chunk_id": _STR},
                "required": ["char_id", "fact_id", "status"]}},
            "reveals": {"type": "array", "items": {"type": "object",
                "properties": {"fact_id": _ID, "revealed_at": _COORD},
                "required": ["fact_id", "revealed_at"]}},
            "item_states": {"type": "array", "items": {"type": "object",
                "properties": {"item_id": _ID, "state": _STR, "at": _COORD,
                               "holder_id": _ID},
                "required": ["item_id", "state", "at"]}},
        },
        ["id", "facts", "beliefs", "reveals"],
    ),
    "editorial-issue": _s(
        "editorial-issue",
        {
            "id": _ID,
            "severity": {"enum": ["blocker", "major", "minor", "note"]},
            "category": _STR, "root_cause_id": _ID, "location": _STR,
            "evidence": _STR, "stet_lock": {"type": "boolean"},
            "reader_impact": _STR, "revision_goal": _STR,
            "status": {"enum": ["open", "accepted", "rejected", "fixed", "stet"]},
        },
        ["id", "severity", "category", "location", "evidence", "status"],
    ),
    "revision-proposal": _s(
        "revision-proposal",
        {
            "id": _ID,
            "kind": {"enum": ["canon_promotion", "draft_promotion", "macro_op",
                              "search_replace", "retcon"]},
            "source_path": _STR, "target_path": _STR,
            "rationale": _STR, "citations": _STR_LIST,
            "status": {"enum": ["pending", "approved", "rejected"]},
        },
        ["id", "kind", "source_path", "target_path", "rationale", "status"],
    ),
    "positioning-brief": _s(
        "positioning-brief",
        {
            "id": _ID, "persona_cluster": {"enum": ["commercial", "literary"]},
            "bisac": _STR_LIST, "comp_titles": _STR_LIST,
            "blurb_contract": _STR, "cover_contract": _STR,
        },
        ["id", "persona_cluster"],
    ),
    "scene-queue": _s(
        "scene-queue",
        {
            "id": _ID,
            "queue": {"type": "array", "items": {"type": "object",
                "properties": {
                    "coordinate": _COORD, "scene_spec": _STR,
                    "status": {"enum": ["queued", "drafting", "auditing", "blocked",
                                        "awaiting_hitl", "done"]},
                    "revision_round": {"type": "integer", "minimum": 0, "maximum": 2}},
                "required": ["coordinate", "status", "revision_round"]}},
        },
        ["id", "queue"],
    ),
}
