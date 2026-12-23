batch=65a506b610c94c457aa9d5f4c0d0470b61650942
tree=52181deacf19fbc516201a6421cf000433961e6c
base=ed93672c04138000de371b57df5c5c09f228bab3
part=h
run.sh shard 6/6 rc=0 seconds=252
  MODE: SCOPED -- 9 script(s) run, 35 scoped out.
  SHARD: 6/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
VERDICT: PASS

Notes: the 'disk full' traceback in the log is the save-failure case of tests/features_surface.py (a save that raises is logged, not raised); the script itself passed.
Model identifier withheld from this artifact by policy.
TOKENS input_tokens=30 output_tokens=10297 cache_creation_input_tokens=47569 cache_read_input_tokens=978880 turns=15
METER started=2026-12-23T18:21:35Z finished=2026-12-23T18:29:55Z wall_s=500 logs_bytes=362344 model=withheld
