batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
base=ed93672c04138000de371b57df5c5c09f228bab3
part=g
cloud-setup --check rc=0 seconds=1
run.sh HPO_FAST_SHARD=5/6 rc=0 seconds=1640
MODE: SCOPED -- 43 script(s) run, 1 scoped out.
SHARD: 5/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
VERDICT: PASS

Notes: the FAIL-matching lines in run.log (a16:debug_inline, a16:debug_capped) are the nightly A16 judge's own negative cases; each is followed by an ok line, and run.sh exited 0.
Shard 5/6 ran 15 scripts under the fast plan (15 start / 15 ok lines in the log). tests/golden.py was SKIPPED by GOLDEN_MODE=drift, as the log states.
TOKENS input_tokens=88 output_tokens=20089 cache_creation_input_tokens=80833 cache_read_input_tokens=2637420 turns=44
METER started=2026-12-23T17:14:56Z finished=2026-12-23T17:45:18Z wall_s=1822 logs_bytes=319173 model=claude-haiku-5-5
