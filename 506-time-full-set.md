Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# time-full-set

Decision: whether a test machine of its own is worth building for round 13; it is only if a full set takes under about 90 minutes.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Check out origin/main at dfbf802919299ce411797f86236c64797bddbb83. No pull request, change nothing.
Your result ref is exactly refs/heads/probe/pre-t-time-full-set; RESULT.md at its root, first line INCOMPLETE until done, a checkpoint every 30 minutes.
1. State the machine: cores, memory, processor, load before you start.
2. From .github/workflows/tests.yml list the commands of these eight jobs: fast (four shards), closures, coverage, coverage-ratchet, mutation, typing, card or browser jobs as they are named there, ci-ratchet. Use the tree's own names; say which cannot run outside GitHub.
3. Run the whole set once, in the background with one log per command, at most as many side by side as there are cores less one; scripts that measure time (tests/gate_lock.py needs-lease names them) alone. Note start and end of each.
4. RESULT.md: a table of command, start, end, minutes, rc; the wall time of the whole set; the sum of all; which command decides the wall time; what was not run. No judgement on red results: stress, coverage and coverage-ratchet are known to be red on this commit.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `time-full-set`