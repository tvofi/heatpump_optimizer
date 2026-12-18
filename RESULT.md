head=12a286251537cb5cf8a4b6f607768eec2ad61a3f
target=12a286251537cb5cf8a4b6f607768eec2ad61a3f
main=88f91c73b84722dd7296e08ee3b7695c35e15279
merged-tree=df3165b556dc09165934d30ac685264b93587bad
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto; ALL TEST SCRIPTS PASSED; stress.py ran alone at the end, passed)
selftests rc=0 83 steps selected by selftest_scope (SCOPED -- 83 step(s) run); all non-bg steps rc 0; launch + prepr, beatd, open-pr, pr-args, update-pr + unread re-run rc 0 (first replay lacked selftest-scope.txt, so the waiters found no bg files: replay fault, re-run fixed)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
Note: origin/main was already contained in HEAD (merge "Already up to date"), merged-tree is HEAD's tree.
VERDICT: PASS
TOKENS input_tokens=135 output_tokens=25283 cache_creation_input_tokens=133015 cache_read_input_tokens=2895456 turns=69
METER started=2026-12-18T14:28:39Z finished=2026-12-18T16:26:40Z wall_s=7081 logs_bytes=2975605 model=claude-sonnet-5-5
