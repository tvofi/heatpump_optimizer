batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
base=ed93672c04138000de371b57df5c5c09f228bab3
part=c
merge-driver rc=0 seconds=0 (untimed setup step)
hastub-import rc=0 seconds=0 (untimed setup step)
run.sh HPO_FAST_SHARD=3/6 (tests/features.py alone) rc=0 seconds=1235
MODE: SCOPED -- 43 script(s) run, 1 scoped out.
SHARD: 3/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
VERDICT: PASS

Only the scoped shard 3/6 was run, as the brief asks. Nonzero rc: none. The Traceback and "Error fetching" lines in the log are expected output of tests that inject failures and assert on them; every test in the shard reports ok. tests/ha_contract.py was scoped out by the gate (not part of this shard's run); its closure claim is the gate's, re-checked by the full suite on push to main.
TOKENS input_tokens=98 output_tokens=44167 cache_creation_input_tokens=458923 cache_read_input_tokens=3102099 turns=48
METER started=2026-12-23T16:42:48Z finished=2026-12-23T17:08:49Z wall_s=1561 logs_bytes=743433 model=claude-haiku-5-5
