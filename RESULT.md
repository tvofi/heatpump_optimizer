batch=988c80f81bb79dd1df5284aba8596b125f4f68d1
tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
base=a19c1343a92f5416c3eb996dfde7bcd195866e54
part=c
merge-driver rc=0 seconds=2
import-check rc=0 seconds=3
run.sh rc=0 seconds=1046
MODE: FULL -- every test script runs, nothing is scoped out. (printed by run.sh; the brief expected GATE_SCOPE=auto to scope it; reported as printed, not interpreted)
SHARD: 3/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
Shard 3/6 ran tests/features.py alone: 1 test script passed here. "ALL TEST SCRIPTS PASSED".
VERDICT: PASS
Note: the Traceback and "Error fetching" lines in the log are output of error-path test cases within features.py; the run's rc is 0.
TOKENS input_tokens=64 output_tokens=14760 cache_creation_input_tokens=63815 cache_read_input_tokens=1976732 turns=32
METER started=2026-12-23T20:00:15Z finished=2026-12-23T20:22:50Z wall_s=1355 logs_bytes=737809 model=claude-haiku-5-5
