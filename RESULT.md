batch=a19c1343a92f5416c3eb996dfde7bcd195866e54
tree=1df804a14ead519c980b682f5b19a7bbc0945816
base=e62f56bbf76f39a2da9adcb5ec0b825167a74618
part=h
run.sh HPO_FAST_SHARD=6/6 rc=0 seconds=825
MODE: FULL -- every test script runs, nothing is scoped out.
SHARD: 6/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
SHARD 6/6: 18 TEST SCRIPT(S) PASSED HERE; the other shards' jobs report theirs
ALL TEST SCRIPTS PASSED
STEP run.sh-6/6 rc=0 825s
Note: tests/stress.py and tests/harness_headers.py were skipped by run.sh in this shard by design (shards 1/6 and 5/6 run them).
VERDICT: PASS

TOKENS input_tokens=50 output_tokens=21280 cache_creation_input_tokens=310204 cache_read_input_tokens=1752912 turns=25
METER started=2026-12-23T18:53:47Z finished=2026-12-23T19:11:46Z wall_s=1079 logs_bytes=567327 model=claude-haiku-5-5
