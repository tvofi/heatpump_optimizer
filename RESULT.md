head=a8edf79de65e75cc1485a965c97f2d79d23de523
target=a8edf79de65e75cc1485a965c97f2d79d23de523
main=edecd2c82e02044f1836a99e06e00ba6779c11cf
merged-tree=4b7eb6b3a4dd3e4e483d08e80edf178ab0c42db9
run.sh rc=0   MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 83 selected steps (full list in selftest_scope select), all rc 0; the five slow ones (prepr, open-pr, pr-args, beatd, update-pr) re-run in a second replay after my first replay omitted selftest-scope.txt; prepr's first run under load failed 1 check with rc 143 (SIGTERM, 607 passed 1 failed), re-run alone: 608 passed, 0 failed, rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: owed-reds printed rc=0 (see log, not reproduced). stress.py passed in the gate run (ran beside the self-test replay; no alone re-run needed as it did not fail). Step regret-oracle-python (actions/setup-python 3.14) is an action, not replayed; the regret-oracle step itself ran rc 0.
TOKENS input_tokens=156 output_tokens=22094 cache_creation_input_tokens=133927 cache_read_input_tokens=3922186 turns=80
METER started=2026-12-18T00:59:39Z finished=2026-12-18T02:41:35Z wall_s=6116 logs_bytes=2993575 model=claude-sonnet-5-5
