Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the fix reviewer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fix-review.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi.

Model: opus because a fix review judges whether a blocked tool is now sound.
Decision: whether the batch builder is accepted or goes back to its fixer.

DELTA REVIEW, round 2, at fd9bd9adc473c064d94bf005fe0c3822371d86c2 (refs/heads/handoff/owner-batch-builder; body on refs/heads/handoff-body/owner-batch-builder). Round 1 blocked a0696d341ccd6dae9575012a23a762b24d7eeb49 (refs/heads/probe/pre-owner-batch-builder-a0696d34-local): check the diff a0696d341c..fd9bd9adc4 and that both blocking findings are resolved; a full re-review needs a named reason. Post your comms INIT line first.

Publish verdict.md (first line `Fix review: merge fd9bd9adc473c064d94bf005fe0c3822371d86c2` or `Fix review: blocked fd9bd9adc473c064d94bf005fe0c3822371d86c2 <class>: <why>`, then `pending-ci: gate`), each finding with a Carry: line, and ev/HEAD.txt to refs/heads/probe/pre-owner-batch-builder-fd9bd9ad-local. No pull request, no other push. No home paths or account names. Then end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r12-owner-batch-builder-r2-fd9bd9ad`