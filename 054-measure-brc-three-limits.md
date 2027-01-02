Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# measure-brc-three-limits

Model: sonnet because a small measuring harness must be written around an existing check, with a given oracle.
Decision: whether three speed limits red at 22fe976d3a are the branch's doing, the box's, or older than the branch.

tvofi/heatpump_optimizer, full history. Measure only: no repair, no re-recorded budget, no pull request; publish on refs/heads/probe/pre-t-measure-brc-three-limits, checkpoint after each part.
Fact: ciproxy/ciproxy-brc-22fe976d-stress-before5026 (RESULT.md, logs/stress1.log) ran tests/stress.py on a Xeon 2.60 GHz box. The check "no scenario exceeds its own recorded cost by the budget factor" failed on shoulder/1z/space (median 44.3 against 37.1), flat/1z/dhw (53.6 against 49.4), light_new/winter (59.6 against 55.0), while the whole sweep took 0.797 of 2ac50c3b08's processor time. The author measured 31.39 and 41.23 for the first two on another machine.
1. On ONE quiet box, one process at a time: the ratio of those three scenarios, plus heavy_old/winter, shoulder/cycle and typical_slab/winter as controls, by stress.py's own solve and reference functions, at four heads: 22fe976d3a, 9ce7f4fa63's base and head if its RESULT names them, 2ac50c3b08, 5f85c2f174. Interleave the heads (one repeat of each in turn), at least 9 repeats, a reference solve beside every solve. Give median, min, max of the ratio AND of the raw processor time, evaluations and simulate steps.
2. Null control: 22fe976d3a against a second checkout of itself.
3. Which of the three exceeds its own recorded limit at 2ac50c3b08 or 5f85c2f174 on the same box? Print the processor name (lscpu) and numpy's BLAS kernel (threadpoolctl or np.show_config).
4. For each of the three at 22fe976d3a: the split of its time by function (cProfile, top 12 cumulative), and against 2ac50c3b08: more evaluations, or dearer ones?
RESULT.md: one table, then a sentence per scenario: BRANCH, BOX or OLDER, with the numbers that show it. Say plainly what was not measured.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-t-measure-brc-three-limits`