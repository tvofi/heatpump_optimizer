Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ci-time-1

Model: opus because it changes what counts as a killed mutant and which job the gate waits for.
Decision: the first part of R13-OWNER-CI-TIME opens as a pull request, is repaired, or is dropped for want of effect.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fix-review.md at main. Head d82171779cbfe3edd5e870d68826eca1437d51dd (refs/heads/handoff-wip/r13-ci-time-1), its report refs/heads/probe/pre-t-build-r13-ci-time-1, the design 22f390a43c with its review notes. The owner's aim: median CI time down 30 to 50 % without losing a check.
1. Part 5, a mutant's run ends at its first new failure. Attack: can a stopped run read as killed where the whole run would not (a failure that is expected, a retry, a child process, a counter of another module, a crash)? Can the null control or a baseline stop? Which of the 28 other drivers would have passed the test for stopping and why are they out?
2. The new process session: a cancelled or timed-out job, prepr.sh on a developer's machine, Ctrl-C: do drivers live on and hold a lease or processors? If they can, name the smallest repair.
3. Part 1c: with the new job, is there a pull request whose changed grader is no longer run, or a gate that no longer waits for it (tools/ci/prelude.py, gate.py, required names)?
4. The effect. The builder measured 4 % on one head against a modelled 29 %. From the timings of the last 30 pull request runs (gh api, read only): how often is `mutation` the job the gate waits for, and what does each of the two parts take off the median time to a green gate? If it is under 2 %, say whether the added code is worth keeping, and which part of the design brings the most: that one is built next.
5. Join with main; both sides read back.
Heavy scripts one at a time; no full suite. RESULT.md on refs/heads/probe/pre-t-review-r13-ci-time-1, first line `Fix review: merge <head in 40>` or `Fix review: blocked <head in 40> <reason>`, then a table for point 4. No pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ci-time-1`