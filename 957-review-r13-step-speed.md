Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-step-speed

Model: opus because it changes when a prepared house model is reused in the solver, where a stale one is a silent wrong plan.
Decision: the step-speed fix opens as the first repair after v12.0.0; its slowness turns `tests / fast` red on main and on pull requests.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fix-review.md at main. Head 4d2b45880f5 on refs/heads/handoff-wip/r13-step-speed, or the newer head its report names (refs/heads/probe/pre-t-fix-r13-step-speed; the builder's last test run may still be going: review the code now, take the figures from the report when it lands). Brief: one simulate_step cost 16.9 us in place of 7.4; the goal was at most 9.
1. Staleness, with a harness of your own: every way a house parameter changes in the running program and in the tests (assignment, in-place change of a list, dict or array, a nested object, replace(), copies, pickling, two houses alternating, threads). A stale plant anywhere is a block.
2. Bit identity against v12.0.0 on houses the builder did not pick, one to three zones, every store.
3. Time: us a step at v12.0.0 and at the head, alternating, and the processor time of dev/audit/rounds/round4/D7/sysid_estimator_frontier.py at both. Is it below 240 s with room on a machine as slow as GitHub's (it read 342 s and 262 s there today at v12's code)? Scale your figure by your own v12.0.0 reading.
4. The mutation sites, the structure budgets (down only), and the join with main.
5. Is this simple and general: no special case for a kind of house.
Heavy scripts one at a time. RESULT.md on refs/heads/probe/pre-t-review-r13-step-speed, first line `Fix review: merge <head in 40>` or `Fix review: blocked <head in 40> <reason>`. No pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-step-speed`