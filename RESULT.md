head=cc3280d1bfa55ce013cc78f701b90f69c95b53c5
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=f29ec41bd4eb6f988227b30f312e96678edb6775
run.sh rc=pending (still running at STOP; no rc recorded) MODE: not reached in the log at STOP
selftests rc=incomplete 17 of 17 steps recorded rc=0 of the 134 selected (replay stopped at STOP; all 17 recorded rc=0; the remaining steps never ran)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: STOPPED-INCOMPLETE (orchestrator STOP at the step above; no PASS claimed; the gate and remaining self-tests were not finished)
Notes: the merge of origin/main 733cc7fc into HEAD was clean (21 files). Self-test steps ran under tools/ci/selftest_step.sh with one RUNNER_TEMP, unset PREPR_SKIP_CODE/PREPR_SKIP_CLOSURES, SELFTEST_TRACE unset. The gate ran with GOLDEN_REF from the merge-base of origin/main and cc3280d1bfa55ce013cc78f701b90f69c95b53c5.
owed-reds printed: tests / typing; validate / validate-hacs.
TOKENS input_tokens=84 output_tokens=22918 cache_creation_input_tokens=81992 cache_read_input_tokens=2651245 turns=42
METER started=2026-12-23T09:44:45Z finished=2026-12-23T09:55:47Z wall_s=662 logs_bytes=97838 model=claude-haiku-5-5
