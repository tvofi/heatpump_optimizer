Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-derived-done-settle

Model: sonnet because the rule is written out here and each case is a self-test row.
Decision: R13-ROSTER-derived-done goes to its review with the rule the owner accepted.

tvofi/heatpump_optimizer, full history with tags; dev/governance/roles/fixer.md at main. Head 28f429e4aed8779f65a6396aca262b8f8c3f88e7; report and BODY.md on refs/heads/probe/pre-t-open-ready-derived-done (fdb3480fa0), whose first section names the question this answers.
The owner's words (2026-12-31): dismissed or moved carries settle a group only beside at least one implemented one, "but any remaining carries must also be routed to live groups". A remaining carry is one that nobody has implemented or dismissed. So a moved carry counts as settled at its source when, at the last group it was moved to, it is either marked implemented or dismissed (with its reason), whatever that group's stage, or still pending and that group can receive carries (live). Pending at a group that cannot receive: not settled, the refusal names the carry and the group.
1. roster_lib.py `_held` by that rule, through every step of a chain of moves; a move in a circle is refused. Self-test rows for: live and pending; finished and implemented; finished and dismissed; finished and pending (red); two moves; the group gone from the roster (red). Each row red with its condition taken away.
2. The "To repair" list in tools/audit/seat/instruments/roster_lib.py.md names the pending-at-a-finished-group case and its command. If `mark-carry` cannot replace a `[moved: ...]` mark, so that a carry cannot be moved on, let it move on (from a moved mark to a new live group only), with a row.
3. The plan_audit.py row that no longer pins anything: repair the row or take the condition out, whichever is true.
4. On the live roster, dev/programme/rosters/wave-r13-groups.json and wave-r12-groups.json at refs/heads/handoff/audit-r13-roster and handoff/audit-r12-roster: how many groups change their reading, by name. Read only.
5. Join with origin/main; the self-tests of the touched files; structure, policy_lint --budgets, brief_lint, prepr.sh scoped. BODY.md and TITLE.txt for the new head.
Push to refs/heads/handoff-wip/r13-derived-done-2; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-derived-done-settle, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-derived-done-settle`