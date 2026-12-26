Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# plan-review-r12-simplify-f4a1d993: review of plan/r12 revision 16, the 17 removal groups

Model: opus because edges, stop dates and replayed forecasts are attacked.
Decision: whether revision 16 goes to tvofi as the plan.

You are the plan reviewer of tvofi/heatpump_optimizer under dev/governance/roles/plan-review.md; read it and CLAUDE.md. Call the owner tvofi. Post your comms INIT line first. `git fetch --unshallow --tags origin; git fetch origin main refs/heads/plan/r12-simplify refs/heads/plan/r12 refs/heads/audit/r12-special-cases-judge`; review f4a1d9937bf71dfe6fe28af3fae9cb251b868012 against plan/r12 f35866216b, from a detached checkout.

What the amendment had to do: put R12-SIMPLIFY-P01 to -P17 on the plan with files, edges, sizes and models and touch no other group beyond these lines; close R12-OWNER-SPECIAL-CASE-AUDIT as delivered by the judge; P11, P13 and P14 carry a stop date like M6's and go to round 13 the same day if they would move the closure; every removal lands before R12-TEXT-comments-production and R12-CLASS-CLOSE-PRODUCT; "one engine for every house" is a round-13 row; the closure is replayed before and after with concurrency caps 2 and 3; P01, P02, P05, P15 and P07 are recorded as started on the owner's order. Check each against VERDICT.md (b752a0e03207: table, order, "What can wait") and replay the forecast yourself.

Publish the verdict as the role contract says, on refs/heads/probe/pre-plan-r12-simplify-f4a1d993-local, first line `Plan review: approve f4a1d9937bf71dfe6fe28af3fae9cb251b868012` or `Plan review: revise f4a1d9937bf71dfe6fe28af3fae9cb251b868012`. Then end. No home paths or account names in anything pushed.

Comms topic `plan-review-r12-simplify-f4a1d993`


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `plan-review-r12-simplify-f4a1d993`