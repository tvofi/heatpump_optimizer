Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# trace-r11-carries

Model: opus because a reworded carry must be told from a lost one.
Decision: carries that were lost between rounds go to round 13's planner.

tvofi/heatpump_optimizer, full history. A mechanical text search finds 241 unmarked carries in round 11's roster and 795 in round 10's (dev/programme/rosters/wave-r11-groups.json and wave-r10-groups.json on main; newer for round 11: refs/heads/handoff/audit-r11-roster), of which one stands word for word in round 12's or 13's (refs/heads/handoff/audit-r12-roster, refs/heads/handoff/audit-r13-roster). Rounds were folded by rewording, by intake groups (R11-INTAKE-R10-RESIDUE and others), by issues and by audits, so most of these are probably settled. Find those that are not.
1. First find how each fold was recorded: the closing notes of rounds 10 and 11, resume notes, dev/programme/HANDOVER.md, issue 3394, refs named *residue*, *intake*, *carry*, and archive tags. Name the record per group; a carry covered by a named record that you opened is settled.
2. Round 11, all 241, one by one: landed (commit), standing in a later roster in other words (where), an open or closed issue, refused with reason, or LOST.
3. Round 10, all 795 the same way, by group where one record settles the whole group. Use subagents side by side (sonnet reads, you judge); no sampling.
4. For every LOST one: is it still true at main 3080188d92? Show the place. Only those still true go on: the live round 13 group that owns the seam, else R13-INTAKE-R12-RESIDUE; tests/ and tools/ items too.
Give roster.txt (`append-carry <GROUP> @texts/<n>.txt`, the text starting "Lost between rounds, from <group> of round <n>: ") and texts/ beside RESULT.md; write no roster yourself. If an item concerns security or privacy, write only its group and position and the words "for the lead", nothing of its content.
Push round 11 as soon as it is done, then round 10. RESULT.md on refs/heads/probe/pre-t-trace-r11-carries, first line INCOMPLETE until done, then `Traced: <n> settled, <n> lost and still true, <n> lost and no longer true`. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `trace-r11-carries`