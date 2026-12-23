batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
base=ed93672c04138000de371b57df5c5c09f228bab3
part=b
setup: merge-driver rc=0; import numpy,homeassistant (PYTHONPATH=tests/hastub) rc=0
run.sh HPO_FAST_SHARD=2/6 rc=0 seconds=1582
  MODE: SCOPED -- 43 script(s) run, 1 scoped out.
  SHARD: 2/6 (tests/entities.py alone)
VERDICT: PASS

Notes: tests/entities.py passed (rc=0). Its output contains FAIL-looking lines from the script's own checks (e.g. a3:roster, a4:bridged); the exit status is 0, and they were not classified here.

TOKENS input_tokens=82 output_tokens=15669 cache_creation_input_tokens=81622 cache_read_input_tokens=2590836 turns=41
METER started=2026-12-23T16:47:37Z finished=2026-12-23T17:18:25Z wall_s=1848 logs_bytes=340662 model=withheld
