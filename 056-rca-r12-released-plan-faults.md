Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# rca-r12-released-plan-faults

Model: opus because it names the causes of released defects.
Decision: what cause, process state and countermeasure the record holds for three released faults and one roster row.

You are the root-cause seat of tvofi/heatpump_optimizer under dev/governance/roles/root-cause.md. Read CLAUDE.md, dev/governance/rules/ and that role file and dev/governance/rules/defect-root-cause.md. Call the owner tvofi. Post your comms INIT line first; publish DONE and end the session. `git fetch --unshallow --tags origin`. No home paths or account names in anything pushed. Open and edit no pull request. Change no file on a branch of the product.

Two questions, one job; you build nothing.

1. Released faults owe a root-cause file (dev/governance/rules/defect-root-cause.md). #4931, #4932 and #4934 have none (#4926 to #4930 are in R12-learned-setting-faults.md at 06b41ffbb3, under dev/audit/rca/). Write one file, dev/audit/rca/R12-released-plan-faults.md, for the three: per issue a named cause and a process state a to d, a cost test with numbers, and a countermeasure or a recorded refusal to build one. For #4934 say what is measured (the issue and refs/heads/probe/r12-slow-device-full-solve-v1120) and that the run over the generality matrix in R12-CLASS-CLOSE-PRODUCT comes first; do not guess its cause.

2. dev/audit/rca/r11-process-flow-shipped-defect.md names the causes of the Process Flow defects released in v11.0.0 and two pull requests, #4331 (part 1) and #4359 (part 2), but the roster row R12-OWNER-PROCESS-FLOW-OVERHAUL needs one value each: caused_by cause (exactly one of #<pr>, another roster group, external or original) and family (a class of dev/audit/config/bugclasses.json; propose a new class only if none fits, with its definition). Decide from the two pull requests' diffs which introduced the defects, and state the process state. 
Publish the file as RESULT.md, with the answer to question 2 in its own section, to refs/heads/probe/rca-r12-released-plan-faults. Set no roster field.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `rca-r12-released-plan-faults`