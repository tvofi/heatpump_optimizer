Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# work-count-w1b: does wave 1b do more solver work than main, independent of the machine?

A measurement job in tvofi/heatpump_optimizer. Change nothing in any pull request; push only the result ref. Never send push notifications.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`.
If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks
longer than 240 s. Run python with PYTHONPATH=tests/hastub. Trees: main = ed93672c04138000de371b57df5c5c09f228bab3, w1b = da7d20be5edd0dacec41f8c16ef4565ab7d79b22.

Method. Run tests/stress.py's sweep on both trees with a DETERMINISTIC counter instead of CPU time: per scenario, objective evaluations, batch rows and
solves, counted by a wrapper around the optimizer's scoring functions, added in a scratch copy only (a driver file outside the tree is best). Time box 30 minutes.
1. First: are the scenarios of the two sweeps identical? (w1b ran 133 checks, main 124: a longer sweep would explain it all.) List what differs.
2. Control: main counted twice gives identical numbers. If not, say so and stop claiming anything from the counter.
3. A table per scenario, main against w1b. PUBLISH IT AT ONCE (step 5) with first line `CKPT table 1`: the orchestrator is waiting for it.
4. For the scenarios that rise: the same count with each production head alone merged on main: #4852 0e78eaec, #4851 fbebb2f2, #4857 b570a55d,
   #4842 0cef5d1f, #4853 27de281a (`git fetch origin <full sha>`; resolve them with `git ls-remote origin refs/pull/<n>/head` or handoff/ refs). Say which pull request adds the work.
5. Publish: an orphan commit holding only RESULT.md (and the counter as evidence) to refs/heads/ciproxy/work-count-w1b; later versions replace it as child
   commits. First lines: main=<sha>, w1b=<sha>, then `VERDICT: <same work | more work: +x% in ...>`. Then post DONE and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `work-count-w1b`