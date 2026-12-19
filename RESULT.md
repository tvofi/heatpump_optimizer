head=53a80f2a5ce3a9d7865ab0fdc174f17a502bd015
target=53a80f2a5ce3a9d7865ab0fdc174f17a502bd015
main=bd62f0945b9f213e990139188f4ef5e89edadc45
merged-tree=735601cbe6dc73262ad945fff1c58886b0b42af7
run.sh rc=0 MODE: SCOPED -- 34 script(s) run, 9 scoped out.
selftests rc=0 83 selected steps (selftest_scope.py select --base origin/main: SCOPED, 83 step(s)); replayed from governance.yml in the merged worktree. First pass: 81 of 86 steps rc 0; the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr) failed only because my replay ran launch before the scope step wrote selftest-scope.txt (replay fault, not the PR). Re-ran scope, launch, the five waiters and unread in order: all rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds (print only, rc 0): tests/closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing, validate-hacs
note: run.log FAIL-tagged lines are self-test fixture output (planted defects) inside passing scripts; run.sh rc=0 and "36 TEST SCRIPT(S) PASSED". stress.py did not fail.
VERDICT: PASS

TOKENS input_tokens=245 output_tokens=41538 cache_creation_input_tokens=186941 cache_read_input_tokens=7316703 turns=126
METER started=2026-12-18T23:21:49Z finished=2026-12-19T00:25:45Z wall_s=3836 logs_bytes=2923147 model=claude-sonnet-5-5
