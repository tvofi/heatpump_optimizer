Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ci-time-3
Model: opus because a program that cuts test scripts can lose a check in silence.
Decision: whether the first of the two changes of `build-r13-ci-time-3` may merge.

Review 12b9456800e8289e0aa52a8afc2672ef95ec4d27 (branch handoff-wip/r13-ci-time-3) by dev/governance/roles/fix-review.md, from a detached worktree. The builder's report, body and evidence: `probe/pre-t-build-r13-ci-time-3`; the earlier review whose notes 1 to 3 it closes: `probe/pre-t-review-r13-ci-time-closures`. Its predecessor r13-ci-time-2 is pull request 5053: review only what this head adds over 34f4e108b4a771d5041502b6da7d62cbda77ea13 (show the range you read).

Attack first: (a) can the cut lose, double or reorder a check, on scripts it was not shown on; what happens when a script grows, gains a top-level statement with a side effect, or fails half way; (b) does a cut lane that ends early read green; (c) is what the lanes cover joined whole, and what if one is missing; (d) the claimed saving: state plainly what this change alone saves (the builder says nothing yet) and whether the second change is worth its cost at a range that starts at 0 %; (e) every added line of machinery: is there a simpler way.
Use your own harness, a mutant for every guard you rely on, and a null control.

Publish on refs/heads/probe/pre-t-review-r13-ci-time-3: RESULT.md, first line `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex>`, findings with file and line, your harness.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ci-time-3`