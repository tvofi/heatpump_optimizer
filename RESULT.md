batch=e62f56bbf76f39a2da9adcb5ec0b825167a74618
tree=6d1cc3827fc714ae2237d0558557af6e090e1751
base=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
part=d
run.sh HPO_FAST_SHARD=4/6 rc=0 seconds=1135
  MODE: FULL -- every test script runs, nothing is scoped out.
  SHARD: 4/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
VERDICT: PASS

Notes: part d only. Parts a-c, g, h, e, i, f are not in this result. No nonzero rc, so no FAIL lines or log tail. The addendum comms loop was not run (inbox-driven; liveness only per the brief).

METER started=2026-12-23T20:08:57Z finished=2026-12-23T20:32:01Z wall_s=1384 logs_bytes=145791 model=claude-haiku-5-5
