head=17971e40a30347a6db64c70969c96fc4bf1d7142
target=17971e40a30347a6db64c70969c96fc4bf1d7142
main=4c2abc55d1e09a0770f5aec31f32d920e14d2a80
merged-tree=b9c8fc0ce28e7f5c097e3a6ed8c91acb284091c6
run.sh rc=0   MODE: SCOPED -- 32 script(s) run, 11 scoped out.
selftests rc=0 83 selected steps replayed (selftest_scope.py select --base origin/main): all rc=0 except the first run of step prepr (607 passed, 1 failed: "and pushes, saying so, when the handoff refusals cannot be run (rc 3 is never a refusal) (got 1, wanted 0)"), run while the gate and other self-tests shared the machine; re-run ALONE with nothing else running: prepr --self-test rc=0, 608 passed, 0 failed. open-pr, pr-args, beatd, update-pr, unread rc=0 (first launch lacked selftest-scope.txt in my replay, a replay fault; re-run after writing it).
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: owed-reds rc=0 (printed only). run.log carries four FAIL lines (a3:roster, a3:orjson, a3:finite, a3:device_class_state_class) naming fixtures sensor.x / sensor.not_ours: negative-control output, the script and run.sh exit 0. tests/stress.py did not fail. Merge of origin/main into head was "Already up to date".
TOKENS input_tokens=218 output_tokens=30120 cache_creation_input_tokens=189082 cache_read_input_tokens=7635675 turns=112
METER started=2026-12-18T05:58:51Z finished=2026-12-18T07:30:02Z wall_s=5471 logs_bytes=2907857 model=claude-sonnet-5-5
