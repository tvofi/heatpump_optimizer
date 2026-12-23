batch=988c80f81bb79dd1df5284aba8596b125f4f68d1
tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
base=a19c1343a92f5416c3eb996dfde7bcd195866e54
part=d
setup merge-driver rc=0 seconds=0 (already-installed)
setup hastub-import rc=0 seconds=0
gate shard 4/6 (HPO_FAST_SHARD=4/6 ./tests/run.sh) rc=0 seconds=1063
MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/workflows/nightly.yml changes the gate itself)
SHARD: 4/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest

Shard 4/6 ran (10 scripts, all ok): tests/edge.py, tests/features_plan.py, tests/frontend.py, tests/features_cycle.py, tests/features_dhw.py, tests/block_duty.py, tests/structure.py, tests/typing_ruler.py, tests/manual_plan.py, tests/open_meteo.py.
Log final line: ALL TEST SCRIPTS PASSED.
Note: one Traceback appears in the log, inside tests/features_plan.py at the #4360 listener-raise check. The traceback is the check's deliberate exception; the same check prints ok and the shard passes.

VERDICT: PASS

TOKENS input_tokens=68 output_tokens=16088 cache_creation_input_tokens=81801 cache_read_input_tokens=1957391 turns=33
METER started=2026-12-23T20:06:37Z finished=2026-12-23T20:29:49Z wall_s=1392 logs_bytes=145795 model=withheld
