Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# stress-samehost-w1b: #4850's same-host stress comparison over wave 1b

A measurement job in tvofi/heatpump_optimizer. Change nothing in any pull request; push only the result ref. Never send push notifications.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`.
If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks
longer than 240 s. PYTHONPATH=tests/hastub. One box, nothing else running.

Take tests/stress.py (and whatever it imports that #4850 changed) from 9d6a1e5c622b443bae9488e5c7e483a8c3714ecf (`git fetch origin pull/4850/head`; read its --help and
docstring for how the same-host baseline is chosen). Run 1: that stress.py over the w1b tree da7d20be5edd0dacec41f8c16ef4565ab7d79b22 with the baseline main
ed93672c04138000de371b57df5c5c09f228bab3. Run 2, the null control: main against main. Report for each: the "same-host sweep CPU ... = N x over M scenario(s)"
line, every FAIL line, the factor it was judged against, the baseline commit and the CPU model.
Publish: an orphan commit holding only RESULT.md to refs/heads/ciproxy/stress-samehost-w1b (push after run 1, replace as a child commit after run 2).
First lines: main=<sha>, w1b=<sha>, `VERDICT: <within the factor | over: ...>`. Then post DONE and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `stress-samehost-w1b`