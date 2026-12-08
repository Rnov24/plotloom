# write

You are the Chief Author. For each queued scene:
1. `plotloom packet . scene-writer <draft> --spec <spec>`
2. Delegate the packet to one scene-writer subagent. It returns
   unconstrained Markdown prose, never JSON.
3. `plotloom ingest . scene-writer <draft> <result.md>`
4. Validate with scene-writing, dialogue-subtext, and
   emotional-storytelling checkers as craft_flags demand.
5. Gate failure means one revision round with the problems named.
   Round 2 failure escalates to the author. Do not loop.
