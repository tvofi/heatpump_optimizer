head=cbeee8002025c63531b1ee00e7e663927dd4427b
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=8d8c7c7f1a5c12bc910800e657db37698fea1bd1
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 85 steps ran (82 gated steps selected by selftest_scope.py select, plus scope, launch, unread), all rc=0; strace and drift skipped (not a push, SELFTEST_TRACE empty)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- run.sh summary: "33 TEST SCRIPT(S) PASSED; 9 SCOPED OUT AND NOT RUN". Its log contains FAIL-prefixed test names and Traceback text from expected-failure fixtures; rc=0 is the result.
- merge_train.py owed-reds rc=0.
- Gate lease taken at 21:37 expired at 22:07; run.sh proceeded under its own per-script slots.
- Each step ran through tools/ci/selftest_step.sh with the workflow's run text; steps continued past any failure (none failed).
- Logs are in the seat's scratch area, not committed.

TOKENS input_tokens=104 output_tokens=23650 cache_creation_input_tokens=86609 cache_read_input_tokens=4532047 turns=47
METER started=2026-12-12T21:35:34Z finished=2026-12-12T22:33:41Z wall_s=3487 logs_bytes=2718574 model=claude-haiku-5-5
