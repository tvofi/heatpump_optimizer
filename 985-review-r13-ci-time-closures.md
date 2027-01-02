Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ci-time-closures

Model: opus because it judges whether a changed merge gate can pass what it refused before.
Decision: may the split `closures` stage merge (fix-review.md; verdict line first).

tvofi/heatpump_optimizer, full history. Independent review of refs/heads/handoff-wip/r13-ci-time-2 at a2d563d0244d7c64c81a17beaae706b260087edb (base main 9fdad610b6; main is now 112bd310b5). Read dev/governance/roles/fix-review.md and dev/governance/rules/{ci-autofix,gate-scoping,defect-root-cause}.md. The builder's result is refs/heads/probe/pre-t-build-r13-ci-time-2; use your own harness, not theirs. The owner's order: median test time down by 30 to 50 % safely, by moving blocks between shards as scripts grow.
1. Can the split stage end green where the whole one was red? A shard that dies, is cancelled, returns nothing, returns an old or a foreign artifact, is rerun alone, runs a script twice or not at all; a head whose own diff changes the plan or the graders; a fork's pull request. Which copy grades, the base's or the head's?
2. `tests/entities.py` now measures the tree once instead of ten times: does every check that read a fresh measurement still get one after the tree was changed by the script itself? Plant a fault for each of the ten places and see it caught.
3. Same verdict: choose three heads of your own, one of them under-scoped, and compare whole against split.
4. The replay: take the 30 runs' times yourself and recompute the median before and after; say what a pull request of the usual kind gains, and the runner minutes.
5. The join with main and with the open pull request #5043 (head 546a9c4677, `git merge-tree --write-tree`), and with refs/heads/deps/r13-ha-types-3; the read set tables of the joined tree.
RESULT.md and the harness on refs/heads/probe/pre-t-review-r13-ci-time-closures; first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex>`. A blocking point needs a case that fails. No pull request, no attribution lines. Aim at 75 minutes; split long runs into parallel parts.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ci-time-closures`