Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# roster-closing-ops

Model: sonnet because every edit has a tool that checks it, and the evidence is on main or in a named report.
Decision: which edits finish the round 12 roster at the last merge, ready to be applied by the orchestrator in one go?

tvofi/heatpump_optimizer, full history. Roster: dev/programme/rosters/wave-r12-groups.json on refs/heads/handoff/audit-r12-roster at 073e388475. You change nothing on origin but your own result ref: you write the operations and try them on a copy.
Rulings behind it: the rest of round 12's unbuilt work moves to round 13 (tvofi, 2026-12-30); R12-OWNER-BUG-CAUSE is one of the groups built in round 13; nothing reads finished whose work is not on main.
Sources: TAG-LIST.md (section C), carries/ and set-bugs-confirmed.json (find it by the reports) on refs/heads/probe/pre-t-m4-one-branch; RESULT.md on refs/heads/probe/pre-t-m4-rehearse (55c85b7f26), section 1 point 5.
1. For each of LATE-REPAIRS, SEAM-solver-tank-credit, SIMPLIFY-P05, -P08, -P10, OWNER-BUG-CAUSE, OWNER-SETUP-TESTS, OWNER-STATELESS-DOCS, OWNER-ROUND-PLAYBOOK, CLOSEOUT-CLEANUP (all R12-): read its brief and carries, and prove from e8abc421c1b92c34d0c03020c4e1b03354bd2833 (pull request 5033, which will be merged) what of it is in the tree, by file and commit. Then propose: finished by 5031, 5033 or an earlier merge; or the rest moved to round 13, in the form roster_edit.py and closeout.py accept for a group that goes on in the next round; CLOSEOUT-CLEANUP and OWNER-ROUND-PLAYBOOK may be the closing itself. A carry without proof stays open and moves with its text.
2. Section C of TAG-LIST.md; homes for issues 4978, 4979, 4980; what closes 4942 and 4932, with the measurement that shows it at e8abc421c1; 4379.
3. The other groups that 5033 finishes (R12-ONE-ENGINE, R12-OWNER-COMBI-LAYERED and what its description names): stage and mark-carry operations, with <MERGE> where the merge commit goes.
4. One batch file per kind, in the order roster_queue.py runs them, tried on a local copy of the roster ref; then loop_ledger.py --require-recorded --round 12, brief_lint.mjs and closeout.py's dry plan over the result: list what still refuses.
RESULT.md on refs/heads/probe/pre-t-roster-closing-ops with the batch files, first line INCOMPLETE until done. No push to the roster ref, no pull request, no issue closed, no comment.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `roster-closing-ops`