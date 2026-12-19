head=a342aedd3c5ca522d0705240b2f7b09865a7fe7c
target=a342aedd3c5ca522d0705240b2f7b09865a7fe7c
main=3b50a93ddc92ca8d5ad41f8b39713af70dc03790
merged-tree=6aaca89134e0cc18f37b58b7c8cdfd1f255300f1
run.sh rc=0 MODE: SCOPED -- 34 script(s) run, 9 scoped out. (36 passed, 8 scoped out and not run)
selftests rc=0 83 steps selected by selftest_scope.py select --base origin/main, replayed from governance.yml (launch first, one RUNNER_TEMP). First replay: 78 steps rc 0, the 5 waiter steps (prepr open-pr pr-args beatd update-pr) failed only because my replay had not written $RUNNER_TEMP/selftest-scope.txt (replay fault, per brief); re-run of launch + those 5 + unread: all rc=0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: merge of origin/main into HEAD was already up to date (no conflict). merge_train owed-reds rc=0 (printed only). stress.py ran alone in run.sh's own alone-lane and passed (859s). run.log contains FAIL-prefixed lines at a3:/a4: (roster, orjson, finite, device_class_state_class, no_constructor_defaults, bridged, failed): these are negative-control output of a script that reported ok; run.sh rc 0. The session worker restarted once mid-run; run.sh and the replay were restarted from scratch. Instrument heartbeat (seat_comms) ran; no STOP received.
TOKENS input_tokens=147 output_tokens=27040 cache_creation_input_tokens=141744 cache_read_input_tokens=5554411 turns=76
METER started=2026-12-19T05:36:03Z finished=2026-12-19T07:47:56Z wall_s=7913 logs_bytes=2918375 model=claude-sonnet-5-5
