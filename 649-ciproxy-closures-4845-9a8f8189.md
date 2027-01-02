Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD CI-PROXY seat, CLOSURES ONLY. Never send push notifications. Write no tool footer, co-author trailer or session link in any commit you produce; check with `git log --format=%B` before pushing.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`; on REFUSE push the result ref below with VERDICT: SETUP-REFUSED and the refusal text, and stop.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.
Discovery reads go through Agent subagents if the frugal routing guard refuses inline work; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json. Never work around a hook.

ROLE: you stand in for ONE GitHub CI job, `tests / closures`, which GitHub cuts off at its 100-minute timeout before it can finish (the runners are slow). Every other check at this head is GitHub's own and is reused, not re-run. You run checks and report; you change NOTHING in the pull request. Never push to the PR branch, never open or comment on a PR, never edit any file you then report on.

The target is named at the END of this prompt: PR, HEAD, REF. Read them there first.
1. `git fetch origin pull/<PR>/head main`. If `git rev-parse FETCH_HEAD` for pull/<PR>/head is not HEAD, report VERDICT: HEAD-MOVED with the sha you saw, and stop.
2. Read the `closures` job (and the `closure-scope` job it needs) in .github/workflows/tests.yml at HEAD. In a detached worktree, check out what GitHub's pull_request run checks out: HEAD merged with origin/main (`python3 tests/env_drift.py --install-merge-driver`, then `git merge --no-edit origin/main`; record origin/main's sha as MAIN). On a conflict the drivers cannot resolve, report VERDICT: CONFLICT and stop.
3. Reproduce the job's steps there, in order, with its env (OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1): derive the case and script list the way `closure-scope` does, between the merge base and HEAD; `tests/host_probe.py`; install strace (`sudo apt-get update && sudo apt-get install -y strace`); if the case is `skip`, the job's fast arm; otherwise `./tests/derive_closures.sh` with `--record-only` (scoped or full exactly as the job selects, GOLDEN_REF as it sets it), then `python -u tests/closure.py check --in-dir <dir>` (`--partial` when scoped) with PYTHONPATH=tests/hastub; then `python3 tests/closure.py no-copies`. The recording may take hours: run it in the background, never cut it off. A failure caused by the environment is reported as an env failure with its text. Never bend a check to make it pass, never edit tests/closures.json.
4. Report: an orphan commit containing only RESULT.md, pushed to refs/heads/REF. RESULT.md has these lines first, in this order:
   head=<HEAD>
   target=HEAD
   main=<MAIN sha>
   merged-tree=<git rev-parse HEAD^{tree} of the merged worktree>
   scope=closures-only (all other checks at this head are GitHub's: GitHub's own lanes at this head; only tests / closures has run past 80 minutes; tests / mutation is the pin lane's)
   closure-scope case=<case> scripts=<n>
   derive_closures rc=<n>
   closure-check rc=<n>
   closure-no-copies rc=<n>
   VERDICT: PASS   (only if every rc above is 0)   | FAIL | CONFLICT | HEAD-MOVED | SETUP-REFUSED
   After those lines: for each nonzero rc, the last 60 lines of its log (no host paths).
Push the ref once and stop. Its existence is the signal the orchestrator reads.

TARGET:
PR=4845
HEAD=9a8f81897dfe5f70a37890f79a95feff52e4156f
REF=ciproxy/4845-9a8f8189


Comms topic `ciproxy-closures-4845-9a8f8189`