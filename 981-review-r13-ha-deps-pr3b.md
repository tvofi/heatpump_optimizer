Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ha-deps-pr3b

Model: opus because it decides a merge that touches the owner's paths and the workflow that may later merge alone.
Decision: the third Home Assistant dependency change merges; round 13's finders wait for it.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fix-review.md at main. A delta review: only ad52e4eac46d552367e43d6f1be98c066fa14075..bafd9cb66cd229cf78d7c6b12f09ba438298e110 (refs/heads/handoff-wip/r13-ha-deps-pr3b). The first round, refs/heads/probe/pre-t-review-r13-ha-deps-pr3 (05ed39fa4f), found one block, the blank line, and nothing else.
1. The block is resolved: tests/structure.py at the head, budget entry equal to main's.
2. ha-typing-bump.yml, job publish: the old lock is now read from PINNED, the head of the job's own checkout, with a pull_request fallback the job's triggers never reach. Can main move between prepare and publish without the skip-base-moved arm seeing it? Show it with the harness in tests/entities.py, main moved before and after the checkout. Can anything but main's own head get into PINNED?
3. The stale-hash self-test: break each of its four checks, see the step's grep refuse; its recorded read set is what a recording of yours gives.
4. The four git sites: throwaway_git.py --check is clean, and the rows still go red for their reason (one mutant each for the bare origin and the clone).
5. tests/entities.py whole, selftest_wiring.py --check, ha_floor.py check, and a merge with origin/main as it is when you end.
Say in one line whether the first round's verdict on everything else carries to this head.
RESULT.md on refs/heads/probe/pre-t-review-r13-ha-deps-pr3b, first line `Fix review: merge bafd9cb66cd229cf78d7c6b12f09ba438298e110` or `Fix review: blocked bafd9cb66cd229cf78d7c6b12f09ba438298e110 <reason>`. Critical path: aim at thirty minutes, run the parts side by side. No attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ha-deps-pr3b`