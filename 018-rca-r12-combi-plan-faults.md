Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# rca-r12-combi-plan-faults

Model: opus because it names the causes of released defects.
Decision: what cause, process state and countermeasure the record holds for three released combi-tank plan faults.

You are the root-cause seat of tvofi/heatpump_optimizer under dev/governance/roles/root-cause.md. Read CLAUDE.md, dev/governance/rules/, that role file and dev/governance/rules/defect-root-cause.md. Call the owner tvofi. Post your comms INIT line first; publish DONE and end the session. `git fetch --unshallow --tags origin`. Nothing private in anything pushed: no home paths, account names or details of any real house; use constructed houses only. Open and edit no pull request. Change no file on a branch of the product; you build nothing.

Three issues of the released v11.2.0: #4938 (a combi tank's plan asks for more power than the pump has) and #4939 (a due disinfection cycle in a combi tank can stay below 60 C) and, as the third fault, #4941 (a 15 minute step reads the combi tank at its start, so hot water power planned while the tank is at its limit brings no heat in the model although the floor makes room in the same step; released in v11.2.0 and v11.3.0; its repair is in batch D2). One record for the three, dev/audit/rca/R12-combi-plan-faults.md: for each the cause and the first release that holds it, and a process state a to d; why no check held the sum of heating and hot water against the pump's maximum; why no combi house stands in the tests' 73-row matrix (tests/generality_matrix.py has no matrix row that is a combi house; verify it); a cost test with numbers; a countermeasure or a recorded refusal to build one. Read the records rca-r12-combi-cold and rca-r12-released-heat-defects first (refs on origin under probe/ and dev/audit/rca/) and write nothing twice: cite them. Where a row is missing from a test matrix, name the roster group R12-OWNER-SETUP-TESTS as its place.

Publish the file as RESULT.md to refs/heads/probe/rca-r12-combi-plan-faults. Set no roster field.

LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `rca-r12-combi-plan-faults`