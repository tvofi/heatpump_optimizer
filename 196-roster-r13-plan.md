Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# roster-r13-plan

Model: sonnet because the source, the target and the count that proves it are given.
Decision: the lead applies the queue file to the live roster.

Turn round 13's approved plan into edits of the live roster, as a queue file the lead runs. tvofi/heatpump_optimizer.
- Live: refs/heads/handoff/audit-r13-roster at 690a3abad796, dev/programme/rosters/wave-r13-groups.json. Draft: refs/heads/plan/r13 at e4dd4e526652eb91e5290cbb87befd3b7184daf6, dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json, with PLAN/CARRY-ROUTES.tsv, GROUPS.md and STATE.md.
- 82 groups are new, 30 stand in both, 32 only in the live file (22 carries-open, 9 not-started, 1 in-progress).
1. Operations in the grammar of tools/audit/seat/roster_queue.py (read its page and `roster_edit.py`; JSON files beside the queue): append each new group; for the 30, set the fields that the draft changes, never losing a live `resume` or carry; move every open carry of the 32 where CARRY-ROUTES.tsv places it, FIRST, then settle the 32 with a stage and reason the tools accept. Keep the top key `cutover`.
2. R12-CLASS-CLOSE-PRODUCT stays open as it is. An id without a section there stays an open carry: name it as unbuilt, nothing more.
3. `wire-issue` for each finding with its issue number (register table in PLAN/source, column issue). D5-s3-42 has none and gets no line.
4. Prove it: run the queue against a scratch copy of the roster branch, then count: groups, open carries before and after (none lost, none doubled), findings (953), edges equal to the draft, `brief_lint.mjs` 0 errors, no cycle. Say what the tools refused.
Output on refs/heads/probe/pre-t-roster-r13-plan: QUEUE file, its JSON files, RESULT.md (INCOMPLETE until `Queue done`). Do not push the roster branch.
- Another session may have to go on from you at any moment: push work in progress at every finished step to your branch's `-wip` twin, with a STATE.md on your result ref (done, next, what was ruled out). If either exists already, go on from it, never from scratch.
- PROGRESS.log and heartbeat on your comms ref as the seat kit says; long runs in the background, independent parts side by side, waits of at most five minutes. Facts about code, tests and tools only. No pull request, no comment on GitHub, no push to plan/r13 or the roster.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `roster-r13-plan`