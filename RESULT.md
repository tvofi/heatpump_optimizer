head=10f49e533e0946ab6fce69d53cbc8d13343bb45e
target=10f49e533e0946ab6fce69d53cbc8d13343bb45e
main=c98544d0236123eb73d1920b19c518d5f5190dc8
merged-tree=2a8216421ba4908461254982ec23f4c88e785a0f
run.sh rc=0 MODE: SCOPED -- 24 script(s) run, 19 scoped out. (26 passed, 18 not run; the FAIL lines in the log are fixture negative controls)
selftests rc=0 83 steps selected by selftest_scope.py (MODE: SCOPED -- 83 step(s) run), replayed from governance.yml; regret-oracle first failed rc 127 only because my replay left its ${{ }} python-path env unsubstituted, re-run with PY unset (python3): rc 0, SELF-TEST passed (64 arms)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=137 output_tokens=21769 cache_creation_input_tokens=102430 cache_read_input_tokens=2815752 turns=69
METER started=2026-12-18T19:04:54Z finished=2026-12-18T20:14:24Z wall_s=4170 logs_bytes=2795871 model=claude-sonnet-5-5
