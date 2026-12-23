batch=e62f56bbf76f39a2da9adcb5ec0b825167a74618
tree=6d1cc3827fc714ae2237d0558557af6e090e1751
base=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
part=c
setup-check rc=0 seconds=unmeasured
run.sh HPO_FAST_SHARD=3/6 rc=0 seconds=1568
  MODE: FULL -- every test script runs, nothing is scoped out. (the batch changes .github/workflows/ci.yml, so the gate runs every script; shard 3/6 ran tests/features.py)
  SHARD: 3/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
VERDICT: PASS
Scope: part c only (shard 3/6 of run.sh, plus cloud-setup check). Parts a, b, d, e, f, g, h, i are reported by their own seats.
METER started=2026-12-23T17:35:41Z finished=2026-12-23T18:05:59Z wall_s=1818 logs_bytes=738131 model=withheld
