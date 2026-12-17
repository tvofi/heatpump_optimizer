head=5b052582e7333400288564c1a57ab4db5829c08a
target=5b052582e7333400288564c1a57ab4db5829c08a
main=99d5cea938fce3eb7836ee9f6c272274def7d642
merged-tree=0fa4d8060cd0f8c81f8f7a44f85158dba4cd63fb
run.sh rc=0 MODE: SCOPED -- 33 script(s) run, 9 scoped out.
selftests rc=0 85 scoped steps selected by selftest_scope.py select --base origin/main, replayed from governance.yml instrument-self-tests (launch first); the five detached ones (prepr open-pr pr-args beatd update-pr) re-run after a replay-side fix (first replay skipped the scope step's selftest-scope.txt), all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
(merge of origin/main was a no-op: PR head already contains main; owed-reds rc=0, printed only. FAIL-text lines in run.log are inside checks that ended ok; run.sh rc 0.)
TOKENS input_tokens=127 output_tokens=18523 cache_creation_input_tokens=95639 cache_read_input_tokens=2559694 turns=65
METER started=2026-12-17T20:34:51Z finished=2026-12-17T22:23:17Z wall_s=6506 logs_bytes=2874563 model=claude-sonnet-5-5
