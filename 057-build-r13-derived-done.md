Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-derived-done

Model: sonnet because the rule is given and real rosters show whether it holds.
Decision: whether a group's "done" can be derived instead of written by hand, ready to merge right after v12.0.0.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation: nothing here merges before v12.0.0 is tagged. No pull request; push to your own result ref only. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. Read dev/governance/roles/fixer.md at main. Build on refs/heads/handoff-wip/r13-derived-done, from main.

A roster group reads as done only if each of its carries names a commit on main that touches the group's files. Everything else reads as open. It lives in the shared roster reader (tools/audit/seat/roster_lib.py), so that a direct edit of the file gains nothing, and is checked again when a roster is pushed (roster_edit.py). Issues close only through the tool that reads this (postmerge.py). carry_audit.py keeps its job.
1. A failing test first, on real rosters of the branch handoff/audit-r12-roster: at df66eba7823, 959f9dc24d8, 370822a417 and 473d73d2f8 groups were marked done that were not; the rule must say open for them. Then show that groups with every carry on main still read done.
2. A group with a carry dismissed for a stated reason, a group moved to the next round, a carry whose commit was re-cut under another hash in a batch merge: what the rule says, and why.
3. --self-test in every file you change; the tools page under tools/audit/seat/instruments/ updated; budgets not raised.
RESULT.md: the rule in five lines, the table of groups where it differs from the roster at its newest commit with the reason for each, rc and last line of each self-test. State facts about records only, nothing about who wrote them.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build-r13-derived-done`