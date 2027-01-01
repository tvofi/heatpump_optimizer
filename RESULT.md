Queue done

# roster-r13-plan

Inputs: live handoff/audit-r13-roster 690a3abad796, draft plan/r13 e4dd4e526652. Main at run time: 080843615d90.

**Not covered by the queue (lead must decide before applying):** roster_edit.py has no op for `findings`, `adr`, `architect_note`, `classes`, `design`, `seam`, `wave`, `lane`, `model`, `merged`, `severity`, `owner_gate`, `prework`, `fitness` on an existing group, and `text` is not a `kind` it accepts. The draft values for the 30 shared groups are in NOT-SETTABLE.json. Until `findings` is written, the queued roster has 794 finding rows, 726 distinct: 68 ids stand in two groups (the new group and the old shared one) and 227 of the draft's 953 are in no group's `findings` list.

## How to run
From a directory holding this ref's files (the `@files/...` paths are relative), run QUEUE-1, -2, -3, -4 in that order, one `roster_queue.py run all --mark --batch --queue QUEUE-N` each, with the usual `--report`, `--edit-checkout`, `--worktree`, `--lint-clone`, and `HPO_ROSTER_LANE=queue-runner`. Four files because `--batch` applies gating ops (stage changes) first, which breaks the order one file would need. QUEUE-1: stages and groups, fields, issues. QUEUE-2: carries and notes. QUEUE-3: settle the 32. QUEUE-4: R12-CLASS-CLOSE-GOV back to carries-open.
Regenerate after the roster moves: `gen.py INPUTDIR OUTDIR REPO` (inputs: live.json, draft.json, plan.json, routes.tsv, table.tsv). mark-carry lines select by text, so they survive appends.

## Proof (scratch copy in a local bare repository; nothing pushed to the roster)
775 queue lines, 0 refused. brief_lint.mjs: 0 errors. Full counts in COUNT.txt.
- Groups: 62 live + 82 new = 144 (112 of the draft, 32 live-only). `cutover` unchanged.
- Open carries: before 275, after 346 = 193 moved + 55 kept on their group + 98 new text carries the draft adds. 27 dismissed with the route's reason. 0 lost, 0 doubled.
- Findings: draft 953, all distinct; see the note above for the roster field. Issue wiring: 952 of 952 finding issues are in the group that holds the finding (876 already there with the group, 76 wired by line, plus 25 draft issue adds with no such finding). D5-s3-42 has no issue.
- Edges: 286 in the draft, 286 in the queued roster for the draft's groups, equal. No cycle.
- The 32: 31 `absorbed` into the group the plan joins them to; none holds an open carry.
- Live resume of the 30: no field lost; notes are appended to. PRODUCT's stage, resume and carries are unchanged.

## What the tools refused or changed
- R13-ARCHITECT-PLAN: `done` is written `carries-open` (no commit on main proves it); it owes no carry. The lead can close it with record-commit once the plan's commit is on main.
- `set-field kind text` (the five R12-TEXT groups): not a kind. Left as live; value in NOT-SETTABLE.json.
- `set-files` needs paths on main: left out of the files lists, not yet in the tree: help_checks.py, help_page.py (package and tests) on R13-HOT-WATER-STEP and R13-HELP-PAGE, plan_start.py on R13-HELP-PAGE.
- A carry destination that is `carries-open` is refused: R12-TEXT-product-strings, -comments-production and -dev-docs are set `not-started` (the draft's stage); R12-CLASS-CLOSE-GOV is `not-started` only while it receives, then restored.

## Choices the lead should check
- Draft carries of the form `GROUP#i: reason` (235) only point at a live carry; they were not appended, the real text is moved instead (CARRY-MOVES.json).
- The draft sets `source` audit (was user) and class `production` on R13-ASSISTANT-REMOVAL, R13-CARD-HOUSE, R13-HELP-PAGE, R13-HOT-WATER-STEP; the queue follows it. `source: user` affects dispatch priority.
- The draft's shorter briefs replace the live briefs of the R12-TEXT groups and others (12 edit-brief).
- The draft's missing `bugs` rows were not deleted. Live `resume.next_step` and stages are kept, except as named above.
- R12-CLASS-CLOSE-PRODUCT keeps its 9 open carries, including those CARRY-ROUTES.tsv would place elsewhere. Unbuilt, in no draft group: D1-s3-05, D1-s3-06, D1-s3-08, D10-s1-03, D10-s1-07.
- 16 issues of the 32 and 8 unwired from shared groups are in no draft group; CARRY-ROUTES.tsv marks all 24 "Closed as completed on GitHub".
- The red history and GitHub issue states were not re-checked here.
