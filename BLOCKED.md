# BLOCKED: box B4, step 3 (FINDERS). No finder ran.

The PreToolUse:Agent hook (frugal@synced plugin, command hook 4) refused every finder start:

> frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

- Tried for all six seats, model opus: subagent_type general-purpose, then frugal:sage (the routing policy's type for parallel deep reviews). Both refused with the same text.
- Not done, as a workaround: setting FRUGAL_ALLOW_EXPENSIVE, editing settings, or running a finder as a cheap worker type with a model override.
- State: prepare READY (rotation_ok, scopes_ok, scopes_rc 0); overlay sha256 matched and laid; all six gates exit 0. Seats D2-s1 D12-s1 D1-s1 D1-s2 D1-s3 D8-s1 were set `running` before the refusal and are now `missing`: none started, none has a report. No CHECK.txt, nothing collected.

Needed: the owner sets FRUGAL_ALLOW_EXPENSIVE=1 in this environment (or exempts finder boxes from the guard), or the brief names an agent type the guard admits. Then fire the box again. Other finder boxes in the same environment would presumably hit the same refusal.
