Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-owner-bug-cause

Model: sonnet because a written spec with a self-test.
Decision: whether every bug's cause is recorded and a round cannot close with a gap.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session. `git fetch -q --unshallow --tags origin`; work from main's tip. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first; before prepr.sh, body_push.sh or policy_lint.mjs --pr-body run once `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash` and follow the line it prints. No home paths or account names in anything pushed. This tool is built this round by the owner's order, an exception to the instrument freeze.

Group R12-OWNER-BUG-CAUSE (row on refs/heads/handoff/audit-r12-roster). Owner order, verbatim: "I want you to add recording the cause of every bug". Spec: extend tools/audit/seat/loop_ledger.py and roster_edit.py, no second record. Every verified objective bug (keyed by finding id or issue, not only per group) gets found_by, owned_by and caused_by = the pull request that introduced it, "original" or "external". A command proposes the cause from the fix's own changed lines (blame to the introducing merge); the fix reviewer confirms or corrects it, never the fixer. `--require-recorded` refuses a round close with a gap. Then backfill round 12's judged bugs and the escapes from the merged fixes' root-cause files and blame, and print `injected` for the first time, whole and per dimension; unread stays unread, never guessed, and the unread ones are listed. Null: a planted wrong cause is refused; a deleted row reddens. Roster writes are not yours: hand the backfill over as data plus the command that writes it.

Hand off as refs/heads/handoff/r12-owner-bug-cause, body on refs/heads/handoff-body/r12-owner-bug-cause (tools/audit/seat/body_push.sh). A new tracked file is classified (a measured closure or tests/closure.py's INERT list).

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-owner-bug-cause`