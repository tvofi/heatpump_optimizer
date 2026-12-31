# BLOCKED: box B8, round 13, step 3 (FINDERS)

No finder ran. Steps 0 to 2 are done (READY rotation_ok=true scopes_ok=true scopes_rc=0; overlay sha256 matched and laid).

Starting D13-s1, D13-s2 and D13-s3 as Agent subagents on the model the brief names was refused, all three, by the
PreToolUse:Agent hook `guard_expensive.sh` of the synced `frugal` plugin:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

Read from the hook's source, not tried: it refuses general-purpose, Explore, Plan, claude and sage, and an Agent call with no type.
Not done, because the brief forbids working around a hook: starting a finder under a cheap worker's type with the
model overridden, setting FRUGAL_ALLOW_EXPENSIVE, or editing any settings. No sonnet or haiku finder was started either,
because the brief fixes the model per seat.

To unblock, the owner either
1. sets FRUGAL_ALLOW_EXPENSIVE=1 in this cloud environment's variables (or takes the frugal plugin out of it), or
2. names in the brief an agent type the guard allows, and says that it may carry the seat's model.

Then the box needs a new fire: claim/q12/finder-r13-B8 is still held by this one, and this seat may not write that ref.
The three seats are `missing`, which `gate` starts again. This file stays on the wip ref until a later fire removes it.
