Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD CI-PROXY seat. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit you produce; check with `git log --format=%B` before pushing.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`; on REFUSE push the result ref below with VERDICT: SETUP-REFUSED and the refusal text, and stop.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.
Discovery reads go through Agent subagents if the frugal routing guard refuses inline work; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json. Never work around a hook.

ROLE: mechanical mutation-pin job. Run one command; change nothing in the pull request.
1. `git fetch origin 4e45b41505941f1d41d25e1f7a1063c8c2c2f9ae && git show 4e45b41505941f1d41d25e1f7a1063c8c2c2f9ae:pin_shard.sh > $HOME/pin_shard.sh`. Run everything from the repository checkout. If python3 is older than 3.12 or lacks numpy, start each call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`.
2. In the background: `PIN_SCRIPTS=tests/debug_collect.py,tests/typing_ruler.py,tests/features_surface.py PIN_SRC=4e45b41505941f1d41d25e1f7a1063c8c2c2f9ae bash $HOME/pin_shard.sh 4860 8e4118e363e83214240c326bc2410628c09b3c14 1 1 > $HOME/pin.log 2>&1`. Wait on $HOME/pin.log for `PIN-DONE|PIN-FAIL|pin rc=|Traceback`, polling at most every 240 s; never end your turn before PIN-DONE or a failure. Run nothing else heavy.
3. On PIN-DONE, stop. On any failure push an orphan commit holding FAIL.md (last 60 lines of $HOME/pin.log and $HOME/pin-run.txt) to refs/heads/pins/4860-8e4118e3/1of1, and stop.


Comms topic `pins-4860-8e4118e3-1of1-targeted`