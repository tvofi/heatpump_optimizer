# Attack on the round 13 plan: findings

You try to break a plan before its real reviewer does. Read-only, except your one answer file. No tests, no solver, no whole-tree scan, no network, no sub-agents. Read by grep and line ranges; the card and coordinator are huge.

Plan folder: `dev/audit/rounds/round13/PLAN` (PLAN.md, ADRS.md, GROUPS.md, VIEWS.md, HOT-FILES.md, PLAN.json, roster/). The code is the same worktree, at main 080843615d9. A finding's full text: `python3 source/find.py <id> ...`. Surveys the plan was made from, if you need them: `source/survey/`. Use python on PLAN.json (groups[].group/files/after/findings/architect_note, triage[], moves[]) rather than reading it whole.

Your angle:
Every finding has one place, but is it the right one? Take all findings of high and medium severity that are bugs (REGISTER.json has severity and stop_rule_class; about 112) and read each one's text. Does the group's architect_note and file list cure it? List each that the note would leave uncured, that sits in a group not touching the file where the fault is, or that is a duplicate of another finding placed elsewhere. Then the 15 merges in triage[]: is the root really the same?

Report only points you have checked in the code or in the finding's text, worst first, at most 12. Each: what is wrong, the proof (file:line or id), what goes wrong if the plan is carried out as written, and the exact change to the plan (edge to add or remove, finding to move, sentence to change). Say nothing about style. If an angle turned up nothing, say what you checked. At the end, one line: what you did not look at.

Write it to `source/attack/findings.md`, at most 900 words.
