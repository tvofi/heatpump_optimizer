head=7555576aaee0d98073c7d03891c10d37f3196b78
target=7555576aaee0d98073c7d03891c10d37f3196b78
main=9700a28d8b56671e0ee926c029df3eb1c675c69c
merged-tree=e37087acec2560772a22a9bbe6b35f6e715c985b
run.sh rc=0 MODE: SCOPED -- 40 script(s) run, 2 scoped out.
selftests rc=0 83 scoped steps (selftest_scope select: SCOPED -- 83 step(s) run) plus launch and unread, replayed from governance.yml
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- run.sh first run exited rc=1: only tests/stress.py failed ("112.1 s of solver CPU vs 1.6 s of reference CPU = 71.60x, over the 68.54x budget"), while my self-test replay ran on the same box. Re-run alone under gate_lock lease (PYTHONPATH=tests/hastub as run.sh sets it): rc=0, ALL 123 STRESS CHECKS PASSED. The alone-run rc is the reported result. No other script failed.
- First replay of the detached self-tests (prepr, open-pr, pr-args, beatd, update-pr) failed rc=1 because my replay never ran the scope step, so $RUNNER_TEMP/selftest-scope.txt was absent and the launch step started nothing (replay fault). Re-run with that file written and launch re-run: all five and unread rc=0.
- merge_train.py owed-reds printed to /tmp/logs/owed.log (not reproduced here).
- merge of origin/main was "Already up to date"; no conflict.

TOKENS input_tokens=190 output_tokens=47900 cache_creation_input_tokens=247239 cache_read_input_tokens=6494177 turns=96
METER started=2026-12-17T12:28:33Z finished=2026-12-17T14:04:12Z wall_s=5739 logs_bytes=2945017 model=claude-sonnet-5-5
