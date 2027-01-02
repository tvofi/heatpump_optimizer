# Attack on the round 13 plan: moves, score and dates

You try to break a plan before its real reviewer does. Read-only, except your one answer file. No tests, no solver, no whole-tree scan, no network, no sub-agents. Read by grep and line ranges; the card and coordinator are huge.

Plan folder: `dev/audit/rounds/round13/PLAN` (PLAN.md, ADRS.md, GROUPS.md, VIEWS.md, HOT-FILES.md, PLAN.json, roster/). The code is the same worktree, at main 080843615d9. A finding's full text: `python3 source/find.py <id> ...`. Surveys the plan was made from, if you need them: `source/survey/`. Use python on PLAN.json (groups[].group/files/after/findings/architect_note, triage[], moves[]) rather than reading it whole.

Your angle:
The architecture moves and the numbers. (1) For each of the ten moves in moves[] with metrics: is it a real transfer of ownership, or does it mostly move a counter? Read the prototype patches in `source/prototypes/` and the code they touch. Would `tools/audit/archscore/` read the same gain when features land in the same files afterwards (new long parameter lists, new duplicated rows, new private reads)? (2) Is the claim true that the 40 % spread rule cannot be met honestly? Search the eighteen seams for an honest move the plan missed, worth 1 or more; read tools/audit/archscore for the metrics and weights. (3) closing_mc.py: find an error in the model that moves the date by more than a day (edges, capacity, late groups, design time, carries), and say in which direction. (4) Statements in PLAN.md that PLAN.json, REGISTER.json or the code contradict.

Report only points you have checked in the code or in the finding's text, worst first, at most 12. Each: what is wrong, the proof (file:line or id), what goes wrong if the plan is carried out as written, and the exact change to the plan (edge to add or remove, finding to move, sentence to change). Say nothing about style. If an angle turned up nothing, say what you checked. At the end, one line: what you did not look at.

Write it to `source/attack/score.md`, at most 900 words.
