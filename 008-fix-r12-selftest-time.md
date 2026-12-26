Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-selftest-time

Model: sonnet because a written spec with timed evidence.
Decision: whether main's instrument self-test check finishes again within its limit.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session. `git fetch -q --unshallow --tags origin`; work from 7d86524ff12e01a0638d0a2e7656a60f1308acfa (refs/heads/handoff-wip/r12-batch-tools-joined-trial, the tools batch's trial join), not from main. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first; before prepr.sh, body_push.sh or policy_lint.mjs --pr-body run once `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash` and follow the line it prints. No home paths or account names in anything pushed.

Size S. Under a freeze exception: main's own check no longer finishes (CI job 160470236138 was cut at 150 minutes after #4924). Files: tools/audit/seat/round_metrics.py (its --self-test mutants run one after another: 229 s grew to 1168 s) and, only if it is just as simple, the trace-rule mutants (55 s grew to 299 s at 0c6d057562). Work: run the mutants in one process pool, one worker per CPU, the way tools/ci/selftest_scope.py fold_jobs already does. Share that code; do not write a second pool. Same mutants, same verdict lines in the same order, no longer time limit, no mutant dropped. Evidence, all three owed: seconds before and after on one box, three runs each, alternating; a planted surviving mutant still reddens the self-test; a crashed worker reddens it instead of being skipped. The review is a delta on 7d86524ff1.

Hand off as refs/heads/handoff/r12-selftest-time, body on refs/heads/handoff-body/r12-selftest-time (tools/audit/seat/body_push.sh).

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-selftest-time`