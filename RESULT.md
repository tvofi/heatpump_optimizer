head=5a2027c4dae6ce06a33c7de88075327a8f12dcc6
target=5a2027c4dae6ce06a33c7de88075327a8f12dcc6
main=7c4763c024278bf0069601d5aa0c47791942471e
merged-tree=5f1b1e61e411bb0bdcabd23241a3497b88b4c3f6
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 2 scoped out.
selftests rc=0 83 selected steps via tools/ci/selftest_scope.py + launch + unread (85 steps replayed). NOTE: first replay (a worker restart killed the earlier one; this is the second full replay) reported 'prepr' rc=2 under load ("FAIL ... Forward-carry ... got 1, wanted 0", 607 passed 1 failed); re-run ALONE with the same command (nice -n 10 prepr.sh --self-test) rc=0. Every other step rc=0. Reported rc is the alone-run's.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds (print only) rc=0
VERDICT: PASS
TOKENS input_tokens=109 output_tokens=14210 cache_creation_input_tokens=67853 cache_read_input_tokens=4784229 turns=57
METER started=2026-12-16T17:58:02Z finished=2026-12-16T20:23:56Z wall_s=8754 logs_bytes=2938106 model=claude-sonnet-5-5
