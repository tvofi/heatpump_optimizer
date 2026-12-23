batch=e8b3a1104bdb6706290005d36cb725b74a6752c2
tree=513c3fb340c7fd71ab97198a1f3133f15169a9ab
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=a
run.sh (HPO_FAST_SHARD=1/4) rc=0 seconds=789
MODE: SCOPED -- 41 script(s) run, 3 scoped out.
SHARD: 1/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
tests/stress.py: ALL 133 STRESS CHECKS PASSED on its first run in the shard; no second run was needed.
structure.py rc=0 seconds=33
policy_lint.mjs rc=0 seconds=72
brief_lint.mjs rc=0 seconds=152
closure.py no-copies rc=0 seconds=9
env_drift.py --claims-only  rc=0 seconds=1
  first line: claims hygiene: 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62 ok
  last line: claims hygiene: 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62 ok
entities.py (run on its own after the shard) rc=0 seconds=1243
  An earlier attempt was killed by my own 230 s timeout (rc=124); it is not counted. The rerun's log reports ALL 3269 ENTITY CHECKS PASSED.
  The log contains 58 "FAIL" lines from planted-failure self-checks; the exit code is 0.

VERDICT: PASS

TOKENS input_tokens=156 output_tokens=28018 cache_creation_input_tokens=130226 cache_read_input_tokens=4702264 turns=77
METER started=2026-12-23T10:44:52Z finished=2026-12-23T11:33:41Z wall_s=2929 logs_bytes=647560 model=omitted-per-repo-rule
