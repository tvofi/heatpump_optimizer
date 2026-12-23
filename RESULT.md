batch=a19c1343a92f5416c3eb996dfde7bcd195866e54
tree=1df804a14ead519c980b682f5b19a7bbc0945816
base=e62f56bbf76f39a2da9adcb5ec0b825167a74618
part=c
run.sh shard 3/6 (HPO_FAST_SHARD=3/6 ./tests/run.sh) rc=0 seconds=1245
STEP run.sh-shard3 rc=0 1245s
MODE: FULL -- every test script runs, nothing is scoped out.
  reason: .github/workflows/nightly.yml changes the gate itself, so every closure is suspect
SHARD: 3/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
Note: GATE_SCOPE=auto was exported; the run printed MODE: FULL, which is the mode as the gate itself printed it. Shard 3/6 was run as printed.
Note: the log's "failed"/"Traceback" lines are expected negative-test output from passing test cases; the run's exit code is 0.
VERDICT: PASS
METER started=2026-12-23T17:57:28Z finished=2026-12-23T18:25:06Z wall_s=1658 logs_bytes=737841 model=withheld-per-policy
