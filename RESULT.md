head=2a1aef02eb5711e6d1ad89ec4954cc1f06871d68
target=2a1aef02eb5711e6d1ad89ec4954cc1f06871d68
main=1a50e099de2c2955cd79d06721002e18b7d9e1fc
merged-tree=0a97e3d1022c08dfdf44ad592e4af62783b7c809
run.sh rc=0 
selftests rc=0 83 steps selected by selftest_scope.py select (SCOPED -- 83 step(s) run); first replay: 78 pass, the 5 detached self-tests (prepr, open-pr, pr-args, beatd, update-pr) failed only because my replay omitted selftest-scope.txt so launch started nothing (replay fault); re-run with it: all 5 + unread rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
Notes: merge of origin/main was a no-op (merge-base == main). owed-reds rc=0. run.log's FAIL lines are self-test negative controls; run.sh rc 0 (42 scripts passed, 1 scoped out). stress.py did not fail.
TOKENS input_tokens=143 output_tokens=15782 cache_creation_input_tokens=90493 cache_read_input_tokens=2517019 turns=72
METER started=2026-12-17T16:58:03Z finished=2026-12-17T18:22:40Z wall_s=5077 logs_bytes=1993597 model=claude-sonnet-5-5
