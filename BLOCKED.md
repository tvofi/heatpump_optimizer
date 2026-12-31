# BLOCKED: box B13, step 3 (finders)

No finder ran. All seven Agent spawns (D17-s1, D17-s2, D17-s3, D6-s4, D6-s5, D6-s6, D6-s7),
each with subagent_type general-purpose, were refused by a PreToolUse:Agent hook. The refusing line:

> PreToolUse:Agent hook error: [command hook 4]: frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session. This hook comes from the frugal@synced plugin.

Not tried, because the brief forbids working around a hook or a refusal: another agent type
carrying the same work, FRUGAL_ALLOW_EXPENSIVE=1, or running a seat in the box's main loop.

Done before the refusal: toolchain check OK; prepare READY (rotation_ok=true scopes_ok=true
scopes_rc=0, seat counts rc=0); overlay checksum matched and laid over the export; every gate exit 0, no NOTE.

To unblock, one of: set FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment's variables, disable the
frugal plugin for this environment, or name in the brief an agent type the hook allows. Then re-fire the box;
no seat is marked reported, so all seven run.
