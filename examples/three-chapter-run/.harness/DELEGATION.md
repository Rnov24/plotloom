# Delegation protocol (agentic-first)

The host agent is the Chief Author. Subagents are isolated workers
with bounded packets; deterministic CLI gates judge their output;
the human promotes canon and accepted prose.

Per scene:
1. plotloom packet . scene-writer books/book-01/drafts/ch-01/sc-01-x.md      --spec books/book-01/planning/ch-01/sc-01-x.yaml
   Delegate the packet to ONE scene-writer subagent.
2. Save its JSON result, then:
   plotloom ingest . scene-writer <draft> result.json
   (writes the draft, backs up the prior round, increments the
   revision counter; round > 2 escalates to the human)
3. Delegate plot-critic, continuity-auditor, voice-critic packets
   in parallel. Ingest each result separately.
4. Fix blocker/major issues via a new scene-writer packet carrying
   problems_to_fix, or escalate at max_revisions = 2.
5. Delegate consolidator; ingest stages a canon proposal.
6. Human reviews: plotloom review . list / approve / reject.

Rules: at most 3 skills per subagent turn; critics never see each
other or author/date metadata; the writer never sees raw canon or
withheld facts (the packet context pack is POV-filtered); nobody
writes series/locked/, craft/, books/*/raw/, or series/bible/
directly. There is no direct-API path; the host agent is the model
call an OpenAI-compatible API directly when no host agent exists.
