Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# measure-brc-frozen

Model: sonnet because an existing harness is run again at given heads, with a given oracle.
Decision: which speed limits of tests/stress.py the frozen big batch still exceeds, and the value each would be raised to.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Measure only: no repair, no changed budget, no pull request. Publish on refs/heads/probe/pre-t-measure-brc-frozen, a checkpoint after each part.
The harness is on refs/heads/probe/pre-t-measure-brc-three-limits at 0dd01c31eeb9 (harness/worker.py, drive.sh, table.py): use it as it is; only the tree list changes. If it does not run at the new head, say so and stop.
Trees, each its own checkout: head = 948da55b12ecec673ed78b4488912f4f82f06f70; head2 = a second checkout of it (null control); before = 22fe976d3a84ef1de4d20fa3fb600c302f7b2acc; old = 2ac50c3b08; main = dfbf802919.
1. First run tests/stress.py whole once at head and list EVERY scenario it reports over its own recorded limit, with its ratio, and every one below a third of its limit.
2. One quiet box, one process at a time, 11 repeats, one of each tree in turn, a reference solve beside every solve: the three scenarios shoulder/1z/space, flat/1z/dhw and light_new/winter, each further one part 1 names, and heavy_old/winter and shoulder/cycle as controls. Median, min and max of the ratio and of the processor time, evaluations, simulate steps, objective.
3. Per scenario over its limit in part 2 by its median at head: the 11 readings of head and of head2, sorted, the highest of head's 11, and that value divided by three. Do not discard a reading; if one is far off, show the load beside it.
Print lscpu's model name, numpy's BLAS kernel and the load average. RESULT.md: the table, then one line per scenario: OVER or WITHIN, with the numbers. Say plainly what was not measured.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `measure-brc-frozen`