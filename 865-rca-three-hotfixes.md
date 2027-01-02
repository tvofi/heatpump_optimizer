Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model: opus because a root-cause analysis names a cause and a process state, which no test makes.
Decision: which countermeasure, if any, joins the round 13 gate groups before round 13's fixers start.

# rca-three-hotfixes: the root cause of three red-main hotfixes in v11.3.4

Repository tvofi/heatpump_optimizer. Read only except your own result branch probe/pre-t-rca-three-hotfixes: RESULT.md (first line `INCOMPLETE` or `DONE`) and one record per cause as dev/audit/rca/<id>.md, ready to land. Contract: dev/governance/roles/root-cause.md and dev/governance/rules/defect-root-cause.md on main, read them first.
Run `git fetch --unshallow --tags origin` first.

- #4993 fix/r12-hotfix-main-policy-docs: fd_gradient `_ThreadHandle._library` renamed to `library` (1 file, +2 -2)
- #4999 fix/r12-hotfix-main-entry-type: the type of settings_index's learned_note entry (1 file, +2 -1)
- #5003 fix/r12-hotfix-batchk-m8: main red after #4997 (batch K) met #4966 (M8) (26 files, 3 of them production)

For each: the merge that brought the red (by `git log -S` and the first red run on main), which check found it, whether a cheaper check existed and was run at that pull request's head, whether that head had been tested together with main as it then was, the process state (a) to (d) with evidence, and the cost test with numbers. Then say whether the three are one family. Before proposing anything, read the R13-GATE-* groups on refs/heads/handoff/audit-r12-roster: if one of them already prevents it, say so and build nothing. "No countermeasure" is a valid answer.

No opinion on a person or a tool's maker: describe what was done and what was checked. No attribution lines, no machine names or home paths. Interim push every 20 minutes. End after 80 minutes at most.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `rca-three-hotfixes`