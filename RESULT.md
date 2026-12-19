head=0094206b4a1a4e27aa4d233deb4fd6dfe4d44bb1
target=0094206b4a1a4e27aa4d233deb4fd6dfe4d44bb1
main=841de52392807b9a74aca70757083f19e16c72f6
merged-tree=c35a3c731ce1dd7ca73d2a9ba668c4237e7cb2c8
run.sh rc=0 MODE: SCOPED -- 34 script(s) run, 9 scoped out. (36 passed, 8 scoped out; the FAIL lines in its log are planted-fixture output of passing scripts)
selftests rc=0 48 steps selected by selftest_scope.py (SCOPED -- 48 step(s) run), replayed from governance.yml in one RUNNER_TEMP, launch first. First pass: 45 steps rc 0; the five waiters (prepr, open-pr, pr-args, beatd, update-pr) failed in 0 s because my replay had skipped the scope step that writes selftest-scope.txt (replay fault). Re-run of launch + those five + unread with that file written: all rc 0 (prepr 985 s, update-pr 280 s).
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
stress.py rc=0 (ran alone inside run.sh, 711 s)
VERDICT: PASS
TOKENS input_tokens=232 output_tokens=37476 cache_creation_input_tokens=205040 cache_read_input_tokens=4513118 turns=118
METER started=2026-12-18T22:38:48Z finished=2026-12-19T00:08:29Z wall_s=5381 logs_bytes=2664583 model=claude-sonnet-5-5
