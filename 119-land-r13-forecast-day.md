Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# land-r13-forecast-day
Model: sonnet because it pins measured mutants and completes a body to a check that says yes or no.
Decision: whether the reviewed weather repair can open its pull request.

The commit `84450037e0c42a82b28f0fca24a183a68dc6c209` (`refs/heads/handoff-wip/r13-stale-forecast-wind`) has a merge verdict (`refs/heads/probe/pre-t-review-r13-stale-forecast-wind`). It adds sites that `tests/mutation_table.py` has not pinned; `prepr.sh` counts five and refuses the body.

1. Start a branch at that commit. Do not change production code or tests, and do not merge main unless `git merge-tree` finds a conflict.
2. `python3 tests/mutation_table.py --scope changed --base $(git merge-base origin/main HEAD) --pin-killed`, then `--max 0`. Commit the pins alone, message `test(mutation): pin the sites the forecast-day repair adds`.
3. A site that survives: say which, why, and whether a check in `tests/features_inputs.py` would kill it. Add no check yourself; if one is owed, stop and say so in the result.
4. Take the body from the text below (each heading there has a backslash before it; remove it), replace the line under `## Head` with your commit, add `## Unpinned sites` as the check words it (each site with its key and disposition, or that none is left), and answer the `mutation` line under `## Red checks`. Name the two line-revert sites with their results in the mutation proof. End when `bash tools/pr/prepr.sh <body>` with `PREPR_SKIP_CLOSURES=1` prints rc=0, with `--pr-group R13-INTAKE-R12-RESIDUE` or the way `prepr.sh` names for the group.

Push the branch to `refs/heads/handoff-wip/r13-forecast-day`. On `refs/heads/probe/pre-t-land-r13-forecast-day`: `RESULT.md` (first line INCOMPLETE until done, then `Land done: <40-hex>`; the pins, the survivors, the last lines of the check), `BODY.md` and `TITLE.txt`. No pull request, no comment, no attribution lines.

## The title

fix(plan): a forecast that has ended repeats its last whole day, wind included

## The body to complete

When the weather service stops answering, the plan goes on from the last forecast it holds. Once that forecast had ended, each step read its last row, so a last row at noon or at night stood for the whole plan, and an earlier repair dropped the wind. Now each step reads the same hour of the forecast's last whole day, for temperature, wind, rain, sun and humidity alike. A thermometer sets the level over that day's swing. A forecast shorter than a day keeps its last row. `plan_step.read_instants` owns the rule. A forecast that still covers the plan gives the same plan as before.

Measured for #4742, which stays open. On 400 made-up weather runs per kind of site, 38 of 40 cells of the demand error are better; the windy site one hour after the end is worse by under half a point.

What it trades, from the review:
- A house without a thermometer, where day and night are about equally warm, gets a demand error under one point higher. Carry: R13-INTAKE-R12-RESIDUE
- Without a thermometer, weather that turns colder in the forecast's last hours and stays cold gives a colder room than before; weather that turned mild and passes gives a warmer one. A house plans again from its measured room, which no run here does. Carry: R13-INTAKE-R12-RESIDUE
- A storm in the last day is repeated. Carry: R13-INTAKE-R12-RESIDUE

\## Head

84450037e0c42a82b28f0fca24a183a68dc6c209

\## Mutation proof

Judged at midnight, and a wind of 25 m/s past the end, each fail 5 checks of `tests/features_inputs.py`. So do the other 13 of the builder's 15 mutants; the review ran eight of the 15 itself. The unchanged tree passes.

\## Null control

A forecast that has not ended: 18 of 18 set-ups (one and two zones, with hot water, with and without a thermometer) have every plan input and plan series identical at base and head. Of 77 earlier cases 56 are identical; the other 21 all have an ended forecast.

\## Figures

- the tests of the rule: `python3 tests/features_inputs.py`
- the structure budgets: `python3 tests/structure.py`

The demand errors come from the harnesses beside the result on `refs/heads/probe/pre-t-fix-r13-stale-forecast-wind`, and the review's on `refs/heads/probe/pre-t-review-r13-stale-forecast-wind`.

\## Architecture score

dS +0.0000. Three structure budgets fall by 8, because five loops over the forecast's columns became one transpose; none is raised.

\## Red checks

none

\## Forward-carry

The three trades above. Carry: R13-INTAKE-R12-RESIDUE

\## Friction

none

\## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `forecast-day`