batch=e62f56bbf76f39a2da9adcb5ec0b825167a74618
tree=6d1cc3827fc714ae2237d0558557af6e090e1751
base=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
part=a
setup: env_drift --install-merge-driver rc=0 seconds=0
setup: PYTHONPATH=tests/hastub import numpy,homeassistant rc=0 seconds=0
setup: cloud-setup.sh --check rc=0 seconds=0
run.sh shard 1/6 (HPO_FAST_SHARD=1/6 ./tests/run.sh) rc=0 seconds=845
  MODE: FULL -- every test script runs, nothing is scoped out (reason: .github/workflows/ci.yml changes the gate itself)
  SHARD: 1/6
structure.py rc=0 seconds=34
policy_lint.mjs rc=0 seconds=74
brief_lint.mjs rc=0 seconds=142
closure.py no-copies rc=0 seconds=12
VERDICT: PASS

Part a covers run.sh shard 1/6 (tests/stress.py and the lines that always run), structure, policy_lint, brief_lint and closure no-copies. Shards 2/6..6/6 are other parts.
METER started=2026-12-23T17:46:35Z finished=2026-12-23T18:10:11Z wall_s=1416 logs_bytes=57239 model=claude-haiku-5-5
