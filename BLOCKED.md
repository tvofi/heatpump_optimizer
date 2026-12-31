# BLOCKED: finder D4-s1 could not be started (box B9, round 13)

Step 3's Agent spawn (subagent_type general-purpose, the exact prompt) was refused by a PreToolUse hook:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

The hook (guard_expensive.sh, plugin frugal@synced) also refuses claude, Explore, Plan and sage. No finder has run; there is no REPORT.json.

Not done, because the brief says never to work around a refusal: setting FRUGAL_ALLOW_EXPENSIVE, or running the finder as a frugal:builder/mechanic. Not run inline: step 3 tells this session not to read the seat file, and this session knows of step 2's overlay, which a finder must not be told of.

Done: init, toolchain check OK, PREPARE READY (rotation_ok, scopes_ok true, scopes_rc 0), overlay sha256 matched and laid.

To unblock, one of:
1. FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment's variables, then a re-fire of the box.
2. A NOTE in the inbox plus a re-fire (this session stops now and no longer polls), naming the allowed route for D4-s1 (which agent type, or inline despite the overlay knowledge).
