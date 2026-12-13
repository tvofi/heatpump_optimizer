head=e4523fb01ef11c4fa62e828865f0caa83367abb3
target=HEAD
main=0670a3b6a6a679b8580595934506a2aaf8a6e9b8
merged-tree=10292425bb1256674f105813bb592e0ad3081ce4
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto printed FULL; 'ALL TEST SCRIPTS PASSED'; the FAIL lines in its log are a3/a4 planted-violation evidence inside passing tests)
selftests rc=0 85 step(s) selected by selftest_scope.py select (MODE: SCOPED -- 85 step(s) run); 88 job steps run in CI order via selftest_step.sh, 0 nonzero after one re-run (see notes)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

notes:
- merge of origin/main 0670a3b6 into HEAD: clean, no unmerged paths (merge commit f77ff4c0 in the worktree; tree 10292425).
- selftests: the CI job's 'run:' bodies were driven from governance.yml with GitHub expressions unevaluated. regret-oracle's run body reads PY from ${{ steps.regret-oracle-python.outputs.python-path }} (setup-python, not run here); the first driver pass gave rc=127 for it, then the same body re-ran with PY=python3 (the set-up venv-ci interpreter) and gave rc=0. No other step body carried an expression.
- owed-reds (3e) printed for the record, rc=0. no-copies (3f) rc=0 'closure: no test file defines a symbol production also defines'.
- env: none. No step failed for an environment reason.

TOKENS input_tokens=150 output_tokens=31794 cache_creation_input_tokens=93442 cache_read_input_tokens=7426269 turns=75
METER started=2026-12-13T04:58:45Z finished=2026-12-13T06:25:03Z wall_s=5178 logs_bytes=3000974 model=claude-haiku-5-5
