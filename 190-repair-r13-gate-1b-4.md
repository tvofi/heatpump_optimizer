Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# repair-r13-gate-1b-4

Model: sonnet because the reviewer wrote out each repair and its check.
Decision: a head of step 1b's first pull request that its reviewer can approve.

tvofi/heatpump_optimizer, full history. Work on commit ece06625818b6ac1cb14f3886a2c6616140e952d (the branch that holds it: `git branch -r --contains`). The review is RESULT.md on refs/heads/probe/pre-t-review-r13-gate-1b-2: read it whole. Repair exactly this, nothing else:
1. T1: `.claude/hooks/session-start.sh`, `tee /dev/stderr` truncates the file behind stderr, and empties the hook itself when stderr is closed. Use the reviewer's loop. New checks in the hook's self-test, each seen red on the old line: stderr appended to a file that already holds a line keeps it; stderr closed leaves the hook's bytes alone (run on a copy, never on the tree's own hook). Search the rest of the diff and the tracked shell scripts for the same construction; repair it in files this diff touches, name others.
2. T2: cases `empty` and `rubbish` in `seat_name_fake`, in the loop of at least one caller, red when `seat_name.sh`'s shape rule is taken out.
3. N7: read at most 200 characters of the first line.
Then the self-tests of every script touched and of their callers, `tools/policy/policy_lint.mjs`, `tools/audit/seat/selftest_wiring.py`, the shell hazard and bare array checks. Merge origin/main only on a conflict.
RESULT.md (first line INCOMPLETE until done, then `Repair done: <40-hex>`), BODY.md and TITLE.txt (from refs/heads/probe/pre-t-build-r13-gate-1b-3, brought to the new head) on refs/heads/probe/pre-t-repair-r13-gate-1b-4; the code on refs/heads/handoff-wip/r13-gate-1b-4. Long runs in the background, in waits of at most five minutes; PROGRESS.log on your comms ref as the seat kit says. No pull request, no comment. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `repair-r13-gate-1b-4`