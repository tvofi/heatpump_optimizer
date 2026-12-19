head=86d835f9e962fd0744ae68e79615a72bddc40e78
target=86d835f9e962fd0744ae68e79615a72bddc40e78
main=f68df35fe70128e73dc88fa28f593d08fcc17a5c
merged-tree=1c99ba1b7a4ed555c22fbf6878038cd2ff63e7dd
run.sh rc=0 MODE: SCOPED -- 34 script(s) run, 9 scoped out.
selftests rc=0 83 selected steps (selftest_scope select) replayed from the merged worktree; launch first; stress.py ran alone inside run.sh, rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: main added nothing beyond the PR head (merge was "Already up to date"). owed-reds rc=0 (printed only). run.sh's FAIL-prefixed lines (a3:roster, a3:orjson) sit inside a rc-0 run and are not failures. In my first replay the five waiter steps (prepr, open-pr, pr-args, beatd, update-pr) failed because my replay never wrote selftest-scope.txt, so launch started nothing; I fixed the replay and re-ran launch plus those five: all rc 0.
TOKENS input_tokens=77 output_tokens=11535 cache_creation_input_tokens=70490 cache_read_input_tokens=3033863 turns=40
METER started=2026-12-19T04:51:13Z finished=2026-12-19T06:31:35Z wall_s=6022 logs_bytes=2917850 model=claude-sonnet-5-5
