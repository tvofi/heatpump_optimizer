# Box B5, round 13: BLOCKED at step 3 (no finder ran)

Every finder spawn was refused by the frugal plugin's PreToolUse:Agent hook, "command hook 4", frugal@synced:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

- Tried: all six seats (D2-s2, D12-s2, D7-s2, D7-s1, D7-s3, D8-s2) as `general-purpose`, then all six as `frugal:sage` (the routing table's own type for isolated deep reviews), model opus. 12 of 12 refused with the same line. No subagent started.
- Not tried: FRUGAL_ALLOW_EXPENSIVE=1, or a finder under a worker type (`frugal:builder` with a model override). Both would go round the guard.
- Steps 0 to 2 passed: toolchain OK, Prepare READY (rotation_ok, scopes_ok, scopes_rc=0), overlay sha256 matched and laid.
- To unblock: set FRUGAL_ALLOW_EXPENSIVE=1 in the environment's variables (or name an allowed agent type in the brief), then fire this box again. The claim ref claim/q12/finder-r13-B5 is still held, so claim.sh passes this box over until that ref is released.
