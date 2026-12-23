batch=e8b3a1104bdb6706290005d36cb725b74a6752c2
tree=513c3fb340c7fd71ab97198a1f3133f15169a9ab
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=c
env_drift-claims-only rc=0 seconds=1 (run.sh step, shard 3/4)
run.sh HPO_FAST_SHARD=3/4 rc=0 seconds=2124
MODE: SCOPED -- 41 script(s) run, 3 scoped out.
SHARD: 3/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
NOT RUN in this shard (no changed file in measured closure): tests/arch_score.py, tests/ha_contract.py, tests/layout.py
structure.py rc=0 seconds=n/a (not timed)
policy_lint.mjs rc=0 seconds=n/a (not timed)
brief_lint.mjs rc=0 seconds=n/a (not timed)
closure.py no-copies rc=0 seconds=n/a (not timed)

VERDICT: PASS

TOKENS input_tokens=80 output_tokens=15383 cache_creation_input_tokens=72168 cache_read_input_tokens=2600431 turns=40
METER started=2026-12-23T10:48:29Z finished=2026-12-23T11:35:00Z wall_s=2791 logs_bytes=1059277 model=claude-haiku-5-5
