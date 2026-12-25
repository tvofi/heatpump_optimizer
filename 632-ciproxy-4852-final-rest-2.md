Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# ciproxy-4852-final-rest-2: the remaining tests of #4852 on tree 084aaecc (replaces -rest, which published nothing)
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start
`toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Never work around a hook.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.

1. `git fetch origin da7d20be5edd0dacec41f8c16ef4565ab7d79b22 fa69ae2fb1992634530fb69c4fd98d22a882fb55 e90d23fad6e7d6dba0bf034c506b10f3a5c28783`. Detached worktree at da7d20be,
   `python3 tests/env_drift.py --install-merge-driver`, then `git diff fa69ae2f e90d23fa | git apply --index --3way` and commit. `git rev-parse HEAD^{tree}` must be
   084aaecc6878389f68b4c6d342e3fe8ffa51ce22; else push VERDICT: TREE-MOVED with what you got, and stop.
2. With PYTHONPATH=tests/hastub, one at a time, each log and rc kept (no pipes that lose the rc: run `... > log 2>&1; echo rc=$?`), in this order:
   `python3 tests/features_model.py` FIRST; then `tests/config_flow_steps.py`, `tests/entities.py`, `tests/structure.py`,
   `tests/class_ratchet.py`, `tests/mutation_table.py --base ed93672c04138000de371b57df5c5c09f228bab3`.
3. Right after features_model.py, publish an orphan commit holding only RESULT.md to refs/heads/ciproxy/pre-4852-rest: first lines
   `tree=084aaecc6878389f68b4c6d342e3fe8ffa51ce22` and `VERDICT: RUNNING`, then its rc and every FAIL or XPASS line. (Force-with-lease over your own
   earlier commit; if a ref another seat wrote already holds a complete result, use refs/heads/ciproxy/pre-4852-rest-2.)
4. If features_model.py is red (for example the metamorphic oracle "flat-price 1z valved (carnot=True)" XPASS), run the same script once on plain
   da7d20be5edd0dacec41f8c16ef4565ab7d79b22 and record its rc and the same lines.
5. A red of another script: run it once more alone, and once on plain da7d20be; report both.
6. Replace RESULT.md on the same ref with the full result: `tree=084aaecc6878389f68b4c6d342e3fe8ffa51ce22`, `VERDICT: PASS` only if every command returned 0,
   else `VERDICT: FAIL` with the FAIL lines verbatim; every command with its rc. Then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-4852-final-rest-2`