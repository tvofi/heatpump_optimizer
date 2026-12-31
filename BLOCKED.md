# B6 blocked at step 3 (FINDERS): no finder has started

Refusing line, identical for all six Agent calls (D2-s3, D12-s3, D8-s3, D4-s2, D11-s1, D11-s7):

> PreToolUse:Agent hook error: frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

- Source: hooks/guard_expensive.sh of the synced frugal plugin. It refuses general-purpose, Explore, Plan, claude and sage; FRUGAL_ALLOW_EXPENSIVE is unset in this environment.
- Not done: the variable was not set, and no finder was sent through a permitted worker type with its model raised; either works around the hook.
- Done: PREPARE is READY, the overlay is laid on the export (sha256 matched), all six gates returned 0. Status `missing` here means never started.

What unblocks it, any one:
1. FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment's variables, then a new fire;
2. an inbox NOTE naming the permitted agent type and model for the finders;
3. an inbox NOTE to run the seats inline in the box session, one after another (round 11's D3-s1 was ruled so).
