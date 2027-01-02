Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the fix reviewer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fix-review.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SEAM-money-tariff-F at d95f382e (refs/heads/handoff/r12-fix-money-tariff-f, one commit stacked on batch C's 18316ac139aae34ba22847e37cf577de8c60dd02; take the full sha from the ref). The body is on the handoff-body ref for that branch (it may follow a few minutes after you start). Work from a detached worktree at that head; use your own or the finders' harnesses, never the fixer's.
The group's findings are D17-s1-01, D1-s3-06 and D1-s3-74 (finding texts at design-input/r12-finding-texts f6b271e8, findings/D<n>.md). The commit names D17-s1-01 only: say for each of the other two whether the head or its body closes it, with a number.
The same function is also changed on handoff/r12-fix-config-flow-input at ea9f52cb; check the claim that the bytes are the same, so the two merge in either order.
If the diff reaches the settlement or a solve: ADR-R12-052 (one shared integral-of-COP function) binds it, and count the evaluations against 18316ac1 (count them, do not time them). If it does not, say so in one line.
Publish verdict.md (first line `Fix review: merge <head40>` or `Fix review: blocked <head40> <class>: <why>`, then `pending-ci: gate`) and ev/ (ev/HEAD.txt holds the head) to refs/heads/probe/pre-money-tariff-f-d95f382e-local. Push no pull request branch, open nothing. Heartbeat and checkpoint as the comms text says. Then end your session: no more signs of life.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r12-seam-money-tariff-f-d95f382e`