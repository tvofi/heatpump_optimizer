# Attack on the round 13 plan: features and kinds of house

You try to break a plan before its real reviewer does. Read-only, except your one answer file. No tests, no solver, no whole-tree scan, no network, no sub-agents. Read by grep and line ranges; the card and coordinator are huge.

Plan folder: `dev/audit/rounds/round13/PLAN` (PLAN.md, ADRS.md, GROUPS.md, VIEWS.md, HOT-FILES.md, PLAN.json, roster/). The code is the same worktree, at main 080843615d9. A finding's full text: `python3 source/find.py <id> ...`. Surveys the plan was made from, if you need them: `source/survey/`. Use python on PLAN.json (groups[].group/files/after/findings/architect_note, triage[], moves[]) rather than reading it whole.

Your angle:
Features against kinds of house. For each feature group (R13-TIMED-WISH, THERMOSTAT, HOT-WATER-WISH, SAFE-STOP, CAPS-AND-FLOORS, EMITTER-KNOWN, SENSOR-PLACEMENT, SEAM-OBJECTIVE, HOT-WATER-STEP, SEAM-POWER-LOOP, NZONE-ROOM-LAW, NZONE-ACTUATION, ALL-WELL, MESSAGE-PATH, WHAT-IF-PAGE, HYBRID-SOURCE): which house would be worse off as the plan is written? Kinds: one zone; two floors; zone groups up to 32; behind a mixing valve; combi store in layers, tank in tank, coil; no hot water; on/off pump without a level; no power meter; no room sensor; wood tank; external heat; EUR/NOK prices; no prices for tomorrow; heat curve written slowly through a cloud. Check in the code that such a house exists in the setup and that the harm is real, and whether the plan's text already guards it. Also: does any decision in ADRS.md contradict behaviour a user relies on today (docs/*.md)?

Report only points you have checked in the code or in the finding's text, worst first, at most 12. Each: what is wrong, the proof (file:line or id), what goes wrong if the plan is carried out as written, and the exact change to the plan (edge to add or remove, finding to move, sentence to change). Say nothing about style. If an angle turned up nothing, say what you checked. At the end, one line: what you did not look at.

Write it to `source/attack/houses.md`, at most 900 words.
