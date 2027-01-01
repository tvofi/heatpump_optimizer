Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# bug-cause-fill

Model: sonnet because a tracked command proposes each cause from the changed lines and the rules are written; another seat confirms.
Decision: whether round 12's records can close with every repaired bug's cause filled in, before the tag v12.0.0.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). No pull request; main and the roster branch are not touched. Read first: tools/audit/seat/instruments/loop_ledger.py.md and roster_edit.py.md at main, the group R12-OWNER-BUG-CAUSE in dev/programme/rosters/wave-r12-groups.json on refs/heads/handoff/audit-r12-roster (073e388475), dev/audit/rca/R12-OWNER-BUG-CAUSE.md on refs/heads/handoff/r12-records-lead (752107c378).
Your result ref is exactly refs/heads/probe/pre-t-bug-cause-fill: RESULT.md at its root, first line INCOMPLETE until done; push after each part.
1. Within 20 minutes: on a tree of main with the records branch 752107c378 merged in and the newest roster, run `python3 -I tools/audit/seat/loop_ledger.py --require-recorded --round 12`. How many refusals, in which groups, for which field? Say what is the smallest set that must be filled for it to pass, and what is only wished for.
2. For every bug of round 12 whose repair is merged: run the tool's own command that proposes the cause (blame of the repaired lines back to the merge that brought them in). One row: finding or issue, group, repairing merge, proposed cause, the line that shows it. Where the command cannot decide (new file, moved code, a repair in tests only), look at most five minutes, then write "undecided" with the reason. Work in parallel parts by group.
3. Rows whose repair is not merged: write only "open, no repair merged". Do not look into them and propose nothing.
4. An id without a section stays an open carry: name it as unbuilt, nothing more.
5. The commands that would write the proven rows, ready to run in one batch (roster_edit.py set-field or the record's table, as the tool wants it), tried on a copy; the check of 1 again on that copy.
The causes are proposals: a reviewer confirms them. Facts about code only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `bug-cause-fill`