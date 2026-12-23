batch=65a506b610c94c457aa9d5f4c0d0470b61650942
tree=52181deacf19fbc516201a6421cf000433961e6c
base=ed93672c04138000de371b57df5c5c09f228bab3
part=d
run.sh HPO_FAST_SHARD=4/6 ./tests/run.sh rc=0 seconds=30
MODE: SCOPED -- 9 script(s) run, 35 scoped out.
SHARD: 4/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
Note: shard 4/6 ran no test script; every script it was assigned is scoped out of this tree (its closure touches no changed file). The other shards report theirs.
Merge driver: already-installed. Import check (PYTHONPATH=tests/hastub, numpy and homeassistant): rc=0.
PREPR_ variables unset for this run (env | grep -c PREPR_ = 0).
VERDICT: PASS

TOKENS input_tokens=22 output_tokens=7197 cache_creation_input_tokens=41308 cache_read_input_tokens=682009 turns=11
METER started=2026-12-23T18:12:37Z finished=2026-12-23T18:13:32Z wall_s=55 logs_bytes=14204 model=claude-haiku-5-5
