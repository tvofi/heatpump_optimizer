Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-ci-time-3

Model: opus because cutting the largest test script without losing a check needs judgement.
Decision: the third part of R13-OWNER-CI-TIME (tvofi: median CI time down 30 to 50 %, safely; "ci rebalances itself by moving shards blocks as test script length increases").

tvofi/heatpump_optimizer, full history. Start from refs/heads/handoff-wip/r13-ci-time-2 (a2d563d0244d7c64c81a17beaae706b260087edb, approved) joined with main. Read first: refs/heads/probe/pre-t-build-r13-ci-time-2 (RESULT.md and the folder next/), the approved design refs/heads/probe/pre-t-design-r13-ci-time-2 with its review, and refs/heads/probe/pre-t-review-r13-ci-time-closures (notes 1 to 5).
Build: tests/features.py and tests/features_plan.py cut into parts the plan can place by their recorded seconds, and the coverage job split with them. A part that grows moves by itself. No check is lost, doubled or weakened: prove it by the list of check names before and after, by the coverage figures equal in whole and in parts, and by faults planted in each part. Parts must not depend on each other's order or state; show it by running them in two orders.
Also the review's notes 1 to 3 (a case for the full output folder; HEAD unbound on a dispatch with a skipped case; the rule text on a dead shard, only if one sentence settles it).
Measure: the replay over the same 30 runs and over the review's 30, with ranges, and runner minutes. Below 5 % more gain, stop and say so.
Keep the structural budgets; ask for no raise. If it does not fit one reviewable change, cut it in two and hand over the first.
Commit to refs/heads/handoff-wip/r13-ci-time-3; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-build-r13-ci-time-3; first line INCOMPLETE until done, then `Fix done: <40-hex>`. No pull request, no attribution lines. Split long runs into parallel parts. Aim at 150 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build-r13-ci-time-3`