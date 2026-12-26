Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# check-r12-unbuilt-ids-5b44b10d

Model: sonnet because it checks a given list against one commit.
Decision: which of these ids are struck from two roster rows as built and which stay to be built.

You are a read-only checker of tvofi/heatpump_optimizer. Read CLAUDE.md, dev/governance/rules/ and dev/governance/roles/COMMON.md. Call the owner tvofi. Post your comms INIT line first; publish DONE and end the session. `git fetch --unshallow --tags origin`. No home paths or account names in anything pushed. Open and edit no pull request. Change no file in the tree.

For each id below, say whether it is built on main 5b44b10d9568: BUILT with file:line and the check that would go red if the build were removed (run that check once, and once with the build removed where that is cheap), or NOT BUILT with what you looked for. No third answer; if unsure it is NOT BUILT.

Test ids: D3-s3-04, D3-s3-05, #3800, D9-s3-05, D9-s3-07.
Other ids: #4645, #3313, #3314, #3369, #3637, #3656, #3706, #3758, #3922, #3961, #4616, #4621, #4622, #4623, #4624, #4625, #4626, #4627, #4628, #4629, #4631, #3761, #4560, #4632, #4633, #4635, #4636, #4639.

Read each issue with gh where it works; the roster rows (refs/heads/handoff/audit-r12-roster, dev/programme/rosters/wave-r12-groups.json, groups R12-GOV-merge-classes, R12-GOV-metrics, R12-GOV-selftest-seat, R12-GOV-scan-coverage, R12-SEAM-test-gates-F, R12-SEAM-test-barriers) hold the carries, and the merged pull request is 4924.

Publish RESULT.md (one line per id) to refs/heads/probe/check-r12-unbuilt-ids-5b44b10d.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `check-r12-unbuilt-ids-5b44b10d`