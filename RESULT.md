batch=a19c1343a92f5416c3eb996dfde7bcd195866e54
tree=1df804a14ead519c980b682f5b19a7bbc0945816
base=e62f56bbf76f39a2da9adcb5ec0b825167a74618
part=d
run.sh-shard4 rc=0 seconds=910
  MODE: FULL -- every test script runs, nothing is scoped out. (reason printed: .github/workflows/nightly.yml changes the gate itself)
  SHARD: 4/6 -- 10 test scripts assigned here, all passed: features_plan, features_cycle, features_dhw, block_duty, structure, typing_ruler, manual_plan, open_meteo, edge, frontend
env_drift.py --install-merge-driver rc=0 (reported MERGE-CLAIM: already-installed; rc read from the pipeline's tail)
PYTHONPATH=tests/hastub python3 -c 'import numpy, homeassistant' rc=0
VERDICT: PASS

Notes:
- Run was FULL-mode because the gate treats the nightly.yml change as suspect; the shard ran its fixed plan (HPO_FAST_PLAN) unchanged.
- The Traceback in the log is the intentional #4360 listener-raise control inside features_plan.py; the check passed.
- The comms addendum (seat_comms.sh) was not run: it asks the seat to obey inbox commands. Not needed for the test; no effect on the result.
- Part d covers shard 4/6 only. Other shards (a, b, c, e, f, g, h, i) report their own results.
- Log size: 145796 bytes.

TOKENS input_tokens=74 output_tokens=17488 cache_creation_input_tokens=89832 cache_read_input_tokens=2161659 turns=37
METER started=2026-12-23T18:45:49Z finished=2026-12-23T19:04:41Z wall_s=1132 logs_bytes=145796 model=claude-haiku-5-5
