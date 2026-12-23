batch=988c80f81bb79dd1df5284aba8596b125f4f68d1
tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
base=a19c1343a92f5416c3eb996dfde7bcd195866e54
part=g
run.sh shard 5/6 rc=0 seconds=2219
MODE: FULL -- every test script runs, nothing is scoped out. (as printed by run.sh; the brief's HPO_FAST_SHARD exports were set)
SHARD: 5/6 -- 15 test script(s) passed here
VERDICT: PASS

Scripts in shard 5/6 (all rc 0): run.sh reports 'ALL TEST SCRIPTS PASSED'; harness_headers: 'ALL 117 HARNESS HEADER CHECKS PASSED'. Slowest: arch_score.py 1433s, doc_claims.py 488s, env_drift.py --all 448s.
Log lines containing a FAIL marker are checks named 'fail' in prose (7 'FAIL' lines in the a16 debug checks, all passing scripts); no script returned nonzero.

TOKENS input_tokens=78 output_tokens=26211 cache_creation_input_tokens=214958 cache_read_input_tokens=2668501 turns=38
METER started=2026-12-23T20:08:33Z finished=2026-12-23T20:50:35Z wall_s=2522 logs_bytes=310544 model=claude-haiku-5-5
