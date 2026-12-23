batch=a19c1343a92f5416c3eb996dfde7bcd195866e54
tree=1df804a14ead519c980b682f5b19a7bbc0945816
base=e62f56bbf76f39a2da9adcb5ec0b825167a74618
part=a
run.sh HPO_FAST_SHARD=1/6 ./tests/run.sh rc=0 seconds=789
  MODE: FULL -- every test script runs, nothing is scoped out (reason: .github/workflows/nightly.yml changes the gate itself)
  SHARD: 1/6 -- SHARD 1/6: 1 TEST SCRIPT(S) PASSED HERE; ALL TEST SCRIPTS PASSED
structure.py rc=0 seconds=39
policy_lint.mjs rc=0 seconds=71
brief_lint.mjs rc=0 seconds=146
closure.py no-copies rc=0 seconds=15
VERDICT: PASS

No FAIL lines and no nonzero rc. Stress: ALL 136 STRESS CHECKS PASSED.
stress.py same-host sweep: "same-host sweep CPU: 113.3 s vs baseline 124.2 s = 0.9117x over 54 scenario(s)"; whole sweep 66.16x reference ratio. The baseline is the one stress.py itself records; I did not separately verify which commit that record names.
Stress ran once, inside run.sh; no re-run was needed.
Note: the stress step ran as part of run.sh's lane 1 (3 lanes in parallel: units golden e2e), before the alone-on-the-box phase.

METER started=2026-12-23T18:45:15Z finished=2026-12-23T19:07:51Z wall_s=1356 logs_bytes=56853 model=claude-haiku-5-5
