# BLOCKED: box B1, step 3 (FINDERS). No finder has run.

Steps 0 to 2 passed: setup check OK, prepare READY (rotation_ok, scopes_ok, scopes_rc 0), overlay sha256 matched and laid on the export.

All seven Agent spawns (D0-s1, D9-s1, D2-s4, D5-s1, D6-s1, D10-s1, D11-s4), each of type general-purpose and with the exact prompt of step 3, were refused by the frugal plugin's hook guard_expensive.sh:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

The hook refuses general-purpose, Explore, Plan, claude, sage and a call with no type. FRUGAL_ALLOW_EXPENSIVE is unset in this environment. The box did not set it, and did not put a finder on frugal:builder or another permitted type: that would change the seat's pinned model or sidestep the guard, and the brief forbids working around a refusal.

What would unblock it, either one:
- the owner sets FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment, and the box is fired again;
- a NOTE on the inbox directing that seats run inline in this session, with no Agent spawn (round 11 did this for D3-s1), or naming the permitted agent type and model to use.

The seats are marked missing, so `gate` lets each start later. The box polled its inbox for 30 minutes after this block, got no command that lifts it, and stopped polling: a new command needs this session woken or the box fired again.
