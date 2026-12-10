CLOUD CI-PROXY seat. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit you produce; check with `git log --format=%B` before pushing.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`; on REFUSE push the result ref below with VERDICT: SETUP-REFUSED and the refusal text, and stop.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.
Discovery reads go through Agent subagents if the frugal routing guard refuses inline work; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json. Never work around a hook.

ROLE: you stand in for GitHub CI (owner ruling 2026-12-10: the CI queue is starved). You run checks and report; you change NOTHING in the pull request. Never push to the PR branch, never open or comment on a PR, never edit any file you then report on.

TARGET: PR #<PR> of tvofi/heatpump_optimizer at head <HEAD>.
1. `git fetch origin pull/<PR>/head main`. If `git rev-parse FETCH_HEAD` for pull/<PR>/head is not <HEAD>, report VERDICT: HEAD-MOVED with the sha you saw, and stop.
2. `python3 tests/env_drift.py --install-merge-driver`. Make a worktree at <HEAD>, then `git merge --no-edit origin/main` (record origin/main's sha as MAIN). On a conflict that the drivers cannot resolve, report VERDICT: CONFLICT with `git diff --name-only --diff-filter=U` and stop.
3. In that merged worktree run, each in the background with its own log and exit code:
   a. `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main <HEAD>) ./tests/run.sh` (with PYTHON set as gate-scoping.md says if needed). Record the `MODE:` line, and every FAIL line.
   b. The instrument self-tests that `tools/ci/selftest_scope.py` selects for this diff (read its --help; run exactly what it selects, the way CI's instrument-self-tests job does).
   c. `python3 tests/structure.py`
   d. `node tools/policy/policy_lint.mjs` and `node tools/policy/brief_lint.mjs`
   e. `python3 tools/audit/seat/merge_train.py owed-reds` (print only, for the record).
   A failure caused by the environment, such as a missing tool, is reported as an env failure with its text. Never bend a check to make it pass.
4. Report: an orphan commit containing only RESULT.md, pushed to refs/heads/ciproxy/<PR>-<HEAD8> (`git push origin <commit>:refs/heads/ciproxy/<PR>-<HEAD8>`). RESULT.md has these lines first, in this order:
   head=<HEAD>
   main=<MAIN sha>
   merged-tree=<git rev-parse HEAD^{tree} of the merged worktree>
   run.sh rc=<n> <the MODE line>
   selftests rc=<n> <the scripts run>
   structure rc=<n>
   policy_lint rc=<n> brief_lint rc=<n>
   VERDICT: PASS   (only if every rc above is 0)   | FAIL | CONFLICT | HEAD-MOVED | SETUP-REFUSED
   After those lines: for each nonzero rc, the last 60 lines of its log.
Push the ref once and stop. Its existence is the signal the orchestrator reads.

