# Box B7 BLOCKED at step 3 (start the finders)

No finder ran. Prepare is READY and the overlay is laid; all five gates returned 0.

Each of the five Agent calls (D14-s1, D14-s2, D14-s3, D11-s2, D11-s3; subagent_type general-purpose, model inherited) was refused by a PreToolUse hook of the frugal@synced plugin. The refusing line:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

- hooks/guard_expensive.sh refuses general-purpose, Explore, Plan, claude, sage and a call with no type, unless FRUGAL_ALLOW_EXPENSIVE=1 is in the session's environment. That variable is unset here, and this seat did not try to set it.
- The guard reads the agent type only, so frugal:builder with an opus model override would pass it. Not done: it is a reasoning-tier spawn under a cheap label, and PROMPT.md says never to work around a refusal.
- frugal:builder at its own model (sonnet) would obey the guard but not PROMPT.md's "Model per seat" (claude-opus-5-6). Not done without an order.

What unblocks it, either one:
1. The owner sets FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment's variables, then the box is re-fired.
2. A NOTE on this box's inbox naming the agent type and model the seats are to use. The box stays prepared and polls while this session lives.
