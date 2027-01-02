Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# replay-r13-agent-starts

Model: sonnet because the records are given and the counting rules are fixed.
Decision: build "write the start down first, mark it unknown if no answer comes" only if it would remove more than 20 % of lost or doubled seats. The owner, 31 December: "Run the test only".

tvofi/heatpump_optimizer, full history. Read only; nothing is built.
Records of round 12 and the first day of round 13 on origin: the queue refs/heads/dispatch/q12-* (every version, `git log`), claims refs/heads/claim/q12/*, results refs/heads/probe/pre-t-*, inboxes refs/heads/inbox/*, comms refs/heads/handoff-wip/*-comms and *-comms refs, dispatch and handoff refs and their tags, comments on #3394.
1. For every queued job: queued, claimed, first sign of life, last sign, result, with times. Name what the records cannot say.
2. Count: never claimed (and how long unnoticed), claimed and never finished, claimed twice, the same work queued twice, a machine started that found no job. Show five of each kind by name and check them by hand against the refs.
3. Replay the rule on those records: the start is written before the machine is asked; no sign of life within a limit marks it unknown; unknown is looked at, never started again blindly. Which of the counted cases would it have caught, how much earlier, and which would it have raised for nothing? Try limits of 5, 15 and 30 minutes.
4. The figure: share of lost or doubled starts removed, with its uncertainty, and what the queue's claim refs already prevent.
RESULT.md and the table on refs/heads/probe/pre-t-replay-r13-agent-starts, first line INCOMPLETE until done, then `Replay: <p> % removed`. No host paths, no attribution lines. Aim at an hour.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `replay-r13-agent-starts`