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
7. On a failed gate or a blocker/major critique, collect the smallest
   set of actionable issues. Include quoted strengths the fix should
   preserve. Pass `{"issues": [...], "strengths": [...]}` through
   `packet ... --problems <brief.json>` for focused revision.
   Check that each repair replaces the affected beat instead of adding
   a second version after it. Before structural freeze, if a broken
   opening state or pervasive instruction echo makes the draft unusable,
   give the writer the same scene packet with `current_draft` omitted.
   Keep the brief and any passages to preserve. Ask for a single clean
   scene using the existing revision allowance.
   Escalate unresolved problems after the allowed revision rounds.
   If isolated critique is unavailable, run the same editorial
   checks as separate passes using their respective packets.
   Label them as self-review and show the author the evidence
   and proposed repair before promotion.
