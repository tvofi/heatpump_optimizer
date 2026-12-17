head=f9d80df3c7ffba3e278a1c846153aa7e2cca0929
target=f9d80df3c7ffba3e278a1c846153aa7e2cca0929
main=2d8a4d093dd1c80de57d256f61254b739e57fd56
merged-tree=bca5a54658a75caf71defc3caa18e64541ae7341
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 3 scoped out. (raw rc=1: only tests/stress.py FAILED, run under load from the concurrent self-test replay; re-run ALONE under gate_lock, PYTHONPATH=tests/hastub, rc=0, ALL 123 STRESS CHECKS PASSED)
selftests rc=0 83 selected steps (selftest_scope select --base main) + launch/unread, all rc=0 incl. the 5 waiters prepr/open-pr/pr-args/beatd/update-pr after a replay fix; beatd's first run had 1 FAIL (mutant m9_guard_off, git --version crash, under load) and passed alone: 166 checks, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
Notes: merge of origin/main was "Already up to date" (merged-tree = head's tree). My first waiter replay failed rc=1 because my replay omitted the scope step's selftest-scope.txt; fixed and re-run (replay fault, not PR).
TOKENS input_tokens=148 output_tokens=23986 cache_creation_input_tokens=132302 cache_read_input_tokens=4321912 turns=75
METER started=2026-12-17T11:43:41Z finished=2026-12-17T13:32:35Z wall_s=6534 logs_bytes=2987038 model=claude-sonnet-5-5
