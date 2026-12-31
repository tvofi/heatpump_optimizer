# Box B3 BLOCKED at step 3 (start the finders)

No finder ran. Prepare is READY, the overlay's sha256 matched and it is laid over the export only; all six gates returned 0.

Each of the six Agent calls (D0-s3, D9-s3, D5-s3, D6-s3, D10-s3, D11-s6; subagent_type general-purpose, model inherited) was refused by a PreToolUse hook of the frugal@synced plugin (hooks/guard_expensive.sh). The refusing line:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

- FRUGAL_ALLOW_EXPENSIVE is unset here, and this seat did not try to set it.
- The guard reads the agent type only, so a cheap agent type with an opus model override would pass it. Not done: that evades the guard, and PROMPT.md says never to work around a hook.
- A cheap agent at its own model would not meet PROMPT.md's "Model per seat". Not done without an order.
- Box B7's BLOCKED.md on its wip ref reports the same refusal.

What unblocks it, either one:
1. The owner sets FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment's variables, then the box is re-fired.
2. A NOTE on this box's inbox naming the agent type and model the seats are to use. The box polls every 10 minutes while this session lives.
