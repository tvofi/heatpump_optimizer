batch=988c80f81bb79dd1df5284aba8596b125f4f68d1
tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
base=a19c1343a92f5416c3eb996dfde7bcd195866e54
part=h
merge-driver rc=0 seconds=1
import-check PYTHONPATH=tests/hastub numpy+homeassistant rc=0 seconds=1
cloud-setup --check rc=0 seconds=1
run.sh HPO_FAST_SHARD=6/6 rc=0 seconds=769
  MODE: FULL -- every test script runs, nothing is scoped out.
  SHARD: 6/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
  18 test scripts passed here; log ends "ALL TEST SCRIPTS PASSED"
  Note: run.sh printed MODE: FULL under GATE_SCOPE=auto with GATE_SCOPE_BASE set; reported as printed.
  Note: stress.py and harness_headers.py were skipped by run.sh (they belong to shards 1/6 and 5/6).
VERDICT: PASS
TOKENS input_tokens=56 output_tokens=16139 cache_creation_input_tokens=76834 cache_read_input_tokens=1641653 turns=28
METER started=2026-12-23T20:10:12Z finished=2026-12-23T20:29:06Z wall_s=1134 logs_bytes=572922 model=claude-haiku-5-5
