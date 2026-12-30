# write

You are the Chief Author. Use the creative selection reference in
scene-writing for pivotal scenes. Keep comparisons in the beat sheet
and send only the selected, POV-safe direction and immediate reader
effect in the scene spec. Routine scenes can start with the existing plan.

Use reference/story.md to check paragraph flow and the final page.
For each queued scene:
1. `plotloom packet . scene-writer <draft> --spec <spec>`
2. Give the packet to one writer, including `author_craft` and
   `drafting_steps`. Keep planning comparisons and checker instructions
   with the Chief Author. If the host has no delegation capability,
   write in the same bounded packet context. Return only Markdown prose.
3. Read the opening against the previous scene's ending and find where
   the planned outcome happens on the page. If the reply trails off
   before the turn or includes instructions or planning notes, request
   a complete prose delivery within the existing revision allowance.
   Then run `plotloom ingest . scene-writer <draft> <result.md>`.
   For a physical_sequence, pass the spec to the continuity auditor with
   `--spec <spec>`. Verify each required action in the actual prose using
   quotes in reading order. Check the final location, access and custody.
   A missing or reversed transition needs repair before promotion.
   The deterministic check validates the plan. The auditor checks the prose.
4. Validate `beat_type` and the opening contract per scene with
   scene-writing (`--spec <spec>`), plus dialogue-subtext and
   emotional-storytelling checkers as craft_flags demand.
5. Run retention-and-hook-auditor (`check_hooks.py --spec <spec>`) at
   every chapter boundary, not only when remembered.
6. Run the isolated critics before asking for promotion. For story_end, compare
   the first and last pages and the promised experience. Check the
   decisive moment, its cost, and what intentionally stays open.
   Otherwise at chapter boundaries, read the ending into the next opening when available.
   Confirm what the reader wants to follow and what they can reasonably
   infer. In the beat sheet, record the intended and observed reader
   effects with a short quote. Note the promise that remains open,
   changes, or pays off. If another chapter follows, use that entry
   to plan its opening. Keep undisclosed payoffs out of writer packets.
7. Record a verdict in the beat sheet after reviewing the evidence.
   PASS when the turn works and gates pass. PATCH a local defect.
   ROLLBACK when a revision damages a working passage, using the
   previous draft as the source for a focused repair. REWRITE when
   the staging cannot realize the approved turn. Preserve the scene
   contract and revision count. Escalate changes to the plan.
   PASS ends revision. For other verdicts set action in the problems
   brief. ROLLBACK also needs source_round matching the saved draft
   suffix. REWRITE omits current_draft. Ingest and check the result.
8. On a failed gate or a blocker/major critique, collect the smallest
   set of actionable issues. Include quoted strengths the fix should
   preserve. Pass `{"issues": [...], "strengths": [...]}` through
   `packet ... --problems <brief.json>` for focused revision.
   For an underlength draft, send the packet's measured word deficit
   and range. Expand the pressure, choice and consequence within the
   established scene. For a continuity error, quote the first break
   and follow the same person or object through the revision. Recheck
   the complete result for both length and continuity. If the first repair
   repeats the broken beat, use REWRITE with a compact beginning, middle and
   ending. Give each span a purpose and an approximate share of the target.
   Restate the exact point past which the object cannot change hands again.
   If the rest of the draft works, ask for a replacement passage instead.
   Give the passage's entry and exit states and a word allowance for the
   span. Replace one exact, unique anchor in a working copy. Reread both
   seams, then validate the complete scene before ingesting.
   Check that each repair replaces the affected beat instead of adding
   a second version after it. Before structural freeze, if a broken
   opening state or pervasive instruction echo makes the draft unusable,
   give the writer the same scene packet with `current_draft` omitted.
   Keep the brief and any passages to preserve. When the writer
   repeats the previous ending, invents a new conflict or stops at
   an intention, use a short REWRITE brief. State where everyone
   already is, the first new action, the pressure that changes the
   tactic, and the required final positions. Name any unsupported
   invention to remove. End the brief with the last observable action.
   Keep POV and voice constraints. Check the resulting passage against
   each required transition within the existing revision allowance.
   Escalate unresolved problems after the allowed revision rounds.
   If isolated critique is unavailable, run the same editorial
   checks as separate passes using their respective packets.
   Label them as self-review and show the author the evidence
   and proposed repair before promotion.
