Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD CI-PROXY seat: final test of PR #4852's repair, half "rest". Never send push notifications. No footer, trailer or session link in any commit.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start
`toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Never work around a hook.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.

1. `git fetch origin da7d20be5edd0dacec41f8c16ef4565ab7d79b22 fa69ae2fb1992634530fb69c4fd98d22a882fb55 e90d23fad6e7d6dba0bf034c506b10f3a5c28783`. Detached worktree at da7d20be,
   `python3 tests/env_drift.py --install-merge-driver`, then `git diff fa69ae2f e90d23fa | git apply --index --3way` and commit. `git rev-parse HEAD^{tree}` must be
   084aaecc6878389f68b4c6d342e3fe8ffa51ce22; else push VERDICT: TREE-MOVED with what you got, and stop.
2. With PYTHONPATH=tests/hastub, one at a time, each log and rc kept: `python3 tests/entities.py`; `python3 tests/structure.py`; `python3 tests/class_ratchet.py` (if absent, tools/audit/class_ratchet.py as CI does); the mutation-table check `python3 tests/mutation_table.py --base ed93672c04138000de371b57df5c5c09f228bab3` (static: it must refuse no unpinned site). Name the two new tests of this repair (tests/features_model.py, tests/config_flow_steps.py) in the report if your half runs them.
3. A red: run it once more alone, and once on plain da7d20be; report both.
4. Publish an orphan commit holding only RESULT.md to refs/heads/ciproxy/pre-4852-rest. First lines: `tree=084aaecc6878389f68b4c6d342e3fe8ffa51ce22`, then `VERDICT: PASS` (only if every command
   ran here and returned 0) or `VERDICT: FAIL`, then each command with its rc and the FAIL lines. Then post DONE and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-4852-final-rest`