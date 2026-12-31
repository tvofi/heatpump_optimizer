# BLOCKED: box B16, seat D3-s4 never started

Preparation finished: READY, rotation_ok=true, scopes_ok=true, scopes_rc=0; overlay sha256 matched and it was laid on the export.
Step 3 stopped at the finder's spawn. The brief asks for an Agent subagent on claude-opus-5-6; a PreToolUse:Agent hook of the synced frugal plugin (hooks/guard_expensive.sh) refused it:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

The hook refuses general-purpose, Explore, Plan, claude, sage and an omitted type.

Not done, because each would work around the refusal or change the brief:
- setting FRUGAL_ALLOW_EXPENSIVE=1 from inside the session;
- starting an allowed worker type with its model overridden to opus;
- running the seat on a cheaper model than the brief names;
- running the seat in the box's main loop (the brief says not to read the seat file).

To unblock, the owner either sets FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment's variables or disables the frugal plugin there, then re-fires the box; or the brief names an agent type and model the hook accepts. Any box in this environment that starts a finder the same way meets the same refusal.
No finding was produced and no seat is reported.
