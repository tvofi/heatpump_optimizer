batch=65a506b610c94c457aa9d5f4c0d0470b61650942
tree=52181deacf19fbc516201a6421cf000433961e6c
base=ed93672c04138000de371b57df5c5c09f228bab3
part=a
run.sh HPO_FAST_SHARD=1/6 rc=0 seconds=1
  MODE: SCOPED -- 9 script(s) run, 35 scoped out.
  SHARD: 1/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
  (shard 1/6 ran no script: its scripts were all scoped out; stress.py was scoped out of this tree, not run)
structure.py rc=0 seconds=29
policy_lint.mjs rc=0 seconds=67
brief_lint.mjs rc=0 seconds=133
closure.py no-copies rc=0 seconds=11
VERDICT: PASS
TOKENS input_tokens=36 output_tokens=8940 cache_creation_input_tokens=46958 cache_read_input_tokens=1166972 turns=18
METER started=2026-12-23T17:32:42Z finished=2026-12-23T17:39:36Z wall_s=414 logs_bytes=42949 model=claude-haiku-5-5
