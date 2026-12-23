head=1b20c91bcd978a9eee929cf208cd6443942482a3
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=c903e49de80cfb1d6e275d8b9c72fa45435018cb
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 44 scoped out. (its own summary: 4 TEST SCRIPT(S) PASSED; 42 SCOPED OUT)
selftests rc=STOPPED-PARTIAL 30 of 57 planned steps ran, all rc=0 (launch .. self-tests-outside-seat); cloud-relay and later steps not run; replay stopped on orchestrator STOP
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: STOPPED -- no verdict: orchestrator STOP (CMD 1) ended the run before the self-test replay finished. Not PASS. Not SETUP-REFUSED: cloud-setup --check passed.

Notes: merged worktree was HEAD merged with origin/main (main had moved past the PR base; merge was clean). Gate MODE line recorded verbatim; its count (0) conflicts with its own summary (4 passed); key on the mode line per the rules.
Replay deviations: regret-oracle PY taken from python3 (no setup-python); self-tests run through tools/ci/selftest_step.sh with one RUNNER_TEMP.
TOKENS input_tokens=92 output_tokens=28640 cache_creation_input_tokens=87724 cache_read_input_tokens=2575393 turns=46
METER started=2026-12-23T09:41:58Z finished=2026-12-23T10:08:51Z wall_s=1613 logs_bytes=395629 model=claude-haiku-5-5
