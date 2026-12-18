head=fa4f412e871ac66809b09af959c73419370fffec
target=fa4f412e871ac66809b09af959c73419370fffec
main=3f85f410e7b996a15c4fbc37860b9bf950b19f33
merged-tree=e6db7fe05eed82316cd8229f1bb81e7bfadeba70
run.sh rc=0 MODE: SCOPED -- 24 script(s) run, 19 scoped out.
selftests rc=0 83 steps selected by selftest_scope.py select --base origin/main (SCOPED -- 83 step(s) run), replayed from governance.yml with launch first; all passed. Note: my first replay failed prepr, open-pr, pr-args, beatd, update-pr in 0 s because I had not written $RUNNER_TEMP/selftest-scope.txt (the scope step) so launch started none of them: replay fault, not the PR. Re-run with launch plus those five: all rc 0 (prepr 1040 s, update-pr 275 s). The unread step was not re-run after the fix.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds (print only) rc=0
VERDICT: PASS
TOKENS input_tokens=202 output_tokens=25177 cache_creation_input_tokens=120497 cache_read_input_tokens=6907838 turns=105
METER started=2026-12-18T12:20:51Z finished=2026-12-18T13:55:40Z wall_s=5689 logs_bytes=2784474 model=claude-sonnet-5-5
