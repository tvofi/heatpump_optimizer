# Attack on the round 13 plan: edges and order

You try to break a plan before its real reviewer does. Read-only, except your one answer file. No tests, no solver, no whole-tree scan, no network, no sub-agents. Read by grep and line ranges; the card and coordinator are huge.

Plan folder: `dev/audit/rounds/round13/PLAN` (PLAN.md, ADRS.md, GROUPS.md, VIEWS.md, HOT-FILES.md, PLAN.json, roster/). The code is the same worktree, at main 080843615d9. A finding's full text: `python3 source/find.py <id> ...`. Surveys the plan was made from, if you need them: `source/survey/`. Use python on PLAN.json (groups[].group/files/after/findings/architect_note, triage[], moves[]) rather than reading it whole.

Your angle:
The prerequisite graph. For each of the 25 pairs of groups that share the most files or functions (compute it from PLAN.json; leave out text groups), ask whether one needs the other's result, and whether the edge exists or points the wrong way. Look hardest at: R13-SEAM-STEP-KERNEL / R13-SEAM-SPEED / R13-STEP-INPUT / R13-ONE-ENGINE-END; R13-SEAM-SOLVE-RECORD / R13-SEAM-OBJECTIVE / R13-HOT-WATER-STEP / R13-THERMOSTAT; R13-SEAM-WRITE-DOOR / R13-SEAM-HOLD-LEDGER / R13-SEAM-STEP-PASS / R13-SAFE-STOP / R13-NZONE-ACTUATION; R13-SEAM-FEEDS / R13-HUB-SPLIT / R13-SEAM-READINGS; R13-TIMED-WISH and its readers. Also edges that are not needed and only lengthen the longest chain (the closing date is 22 January; the chain is kernel, speed, room law, room control, form, text, verify, close-out, stamp).

Report only points you have checked in the code or in the finding's text, worst first, at most 12. Each: what is wrong, the proof (file:line or id), what goes wrong if the plan is carried out as written, and the exact change to the plan (edge to add or remove, finding to move, sentence to change). Say nothing about style. If an angle turned up nothing, say what you checked. At the end, one line: what you did not look at.

Write it to `source/attack/edges.md`, at most 900 words.
