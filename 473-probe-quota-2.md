Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# probe-quota-2: one small read-only job (about three minutes)

Use only the box's own ordinary gh, curl and git set-up; report counts, times and rate headers; never print, store or send a token or any part of one, and do not look for credentials anywhere on the box.
1. date -u; then 100 times, one after the other: gh api -i repos/tvofi/heatpump_optimizer/git/ref/heads/main, output discarded; date -u; the x-ratelimit limit, used and reset of the first and the last answer.
2. sleep 120.
3. date -u; then 100 times, one after the other: git ls-remote https://github.com/tvofi/heatpump_optimizer.git refs/heads/main, output discarded; date -u; count how many succeeded.
4. one more gh api -i of the same path: its x-ratelimit limit, used and reset.
Then one line VERDICT: PASS when 1, 3 and 4 gave numbers, else VERDICT: INCOMPLETE.
Publish one file, RESULT.md, to refs/heads/ciproxy/probe-quota-2 (read-only otherwise: no pull request, no other push). Then end your session.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `probe-quota-2`