# Box B14 BLOCKED: the finder seats cannot be spawned

PREPARE is READY (rotation_ok, scopes_ok, scopes_rc=0) and the overlay is laid on the export (sha256 matched). No finder has run; D3-s1 and D3-s2 never started, although this box briefly posted both as `running`.

Step 3 needs one Agent subagent per seat on claude-opus-5-6. The frugal plugin's PreToolUse:Agent hook (guard_expensive.sh) refused all four attempts, `general-purpose` and `frugal:sage` for each seat:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

Not done, because each would work around the refusal: setting FRUGAL_ALLOW_EXPENSIVE, or giving a permitted type (frugal:builder) an opus model override. The hook matches the type name only, so the latter would pass, but it defeats the guard's purpose.

Decision needed, one of:
1. Run the seats inline in this session, one after the other (the answer given to round 11 box D3-top6).
2. Explicitly permit frugal:builder with the opus model as the finder agent.
3. Have the owner set FRUGAL_ALLOW_EXPENSIVE=1 in the environment and dispatch the box again.

Answer as a NOTE on the inbox; this session is polling it.
