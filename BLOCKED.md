# BLOCKED: box B2, round 13, step 3 (FINDERS): no finder started

All seven Agent calls (D0-s2, D9-s2, D5-s2, D6-s2, D10-s2, D11-s5, D7-s4; subagent_type general-purpose, model inherited) were refused by the frugal plugin's PreToolUse:Agent hook. The refusing line, the same each time:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

- Source: hooks/guard_expensive.sh of frugal@synced. It refuses general-purpose, Explore, Plan, claude, sage and a call with no type.
- Not done, as each works around the refusal or changes the brief: setting FRUGAL_ALLOW_EXPENSIVE; a worker type with its model raised to opus; the seats on a cheaper model; the seats inline in this session, which knows of step 2.
- Done: init, toolchain check OK, PREPARE READY (rotation_ok, scopes_ok, scopes_rc=0), overlay sha256 matched and laid, all seven gates 0.
- `missing` means never started. There is no report, CHECK.txt or return commit.

To unblock, either set FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment's variables, or have the brief name an agent type and model the hook accepts. Then release claim/q12/finder-r13-B2 (claim.sh passes over a held box) and fire again. This session stops and no longer polls the inbox.
