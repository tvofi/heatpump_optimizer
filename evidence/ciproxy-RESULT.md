head=eb6742a0c7e9c74457d2ba8ff38faa32b00619d8
target=eb6742a0c7e9c74457d2ba8ff38faa32b00619d8
main=2d8a4d093dd1c80de57d256f61254b739e57fd56
merged-tree=7316ae39bef00ca88df4e61aaae97b5907ef7cc5
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope selected 45 steps (+launch, unread), all rc 0 (replayed from governance.yml run blocks, one RUNNER_TEMP, launch first; regret-oracle ran with PY unset -> python3)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: merge of origin/main was "Already up to date" (main is an ancestor of head). owed-reds rc=0 (print only). The "  FAIL" lines in run.log (74, e.g. a3:roster, a3:orjson, a4:*, hb:*) are negative-control output inside passing self-tests (each followed by its ok line); run.sh exited 0 and printed "38 TEST SCRIPT(S) PASSED; 5 SCOPED OUT" with no failing script line. tests/stress.py ran alone at the tail of run.sh and passed.
TOKENS input_tokens=303 output_tokens=44264 cache_creation_input_tokens=290792 cache_read_input_tokens=7276613 turns=152
METER started=2026-12-17T11:07:43Z finished=2026-12-17T12:23:28Z wall_s=4545 logs_bytes=2618282 model=claude-sonnet-5-5
