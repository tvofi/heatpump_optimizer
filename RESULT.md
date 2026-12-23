batch=e62f56bbf76f39a2da9adcb5ec0b825167a74618
tree=6d1cc3827fc714ae2237d0558557af6e090e1751
base=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
part=h
run.sh-shard-6of6 rc=0 seconds=1591
  MODE: FULL -- every test script runs, nothing is scoped out.
  SHARD: 6/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
  env check: no PREPR_* variables set (unset before the run)
  note: the log contains one "Could not persist the fault record: disk full" traceback from tests/features_surface.py:498; it is an injected OSError in a test that asserts a save that raises is logged, not raised, and the test passed. Disk has 57G free.
  note: XFAIL lines (known defects, counted as expected by the suite) and an intentional negative control (N-leaf-imports-solver --broken rc=1) appear in the log; they are not failures.
VERDICT: PASS

TOKENS input_tokens=60 output_tokens=14035 cache_creation_input_tokens=65219 cache_read_input_tokens=1943915 turns=30
METER started=2026-12-23T18:08:48Z finished=2026-12-23T18:39:57Z wall_s=1869 logs_bytes=556298 model=claude-haiku-5-5
