# BLOCKED: box B11, round 13, step 3 (FINDERS)

No finder ran. Steps 0 to 2 passed: toolchain OK, prepare READY (rotation_ok=true, scopes_ok=true, scopes_rc=0), overlay sha256 matched and laid, all six gates 0.

The refusing line, once for each of the six Agent calls (D16-s1, D16-s2, D16-s3, D5-s4, D5-s5, D5-s6; subagent_type general-purpose, model opus):

    PreToolUse:Agent hook error: frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

Source: `hooks/guard_expensive.sh` of the synced `frugal` plugin. By name it refuses general-purpose, Explore, Plan, claude and sage, and a call with no type.

Not tried, because each would work around the refusal: setting FRUGAL_ALLOW_EXPENSIVE=1, or starting an Opus finder under an agent type the hook does not list.

To unblock, the owner either sets FRUGAL_ALLOW_EXPENSIVE=1 in the finder boxes' cloud environment (or turns the frugal plugin off there), or has the brief name an agent type that is approved for finders. Then re-dispatch B11. Any other finder box in this environment with the same plugin will probably stop at the same step.
