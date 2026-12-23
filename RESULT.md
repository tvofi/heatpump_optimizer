batch=006481eb5cee6bba9e507d0418109a82ba3fae1e
tree=4e8fab87aba13f70098869e6eafe3b99769ffb8b
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=b
run.sh HPO_FAST_SHARD=2/4 rc=0 seconds=1706
MODE: SCOPED -- 41 script(s) run, 3 scoped out.
SHARD: 2/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
VERDICT: PASS (by rc: every rc is 0, as the brief defines it; see the note on FAIL rows below)

Note (not a failure by rc, reported for the reader): the shard log holds 74 lines beginning "FAIL" with rc=0 for run.sh and for tests/entities.py (which ran in the entities lane for 1657 s and printed ok). Samples: a3:roster, a3:orjson, a3:finite, a4:*, a5:*, a8:*, a9:*, a10:*, a12:migrates, a13:currency, a16:debug_inline/debug_capped, and hb:positive_control (timing probe, reads 599-600 ms, retried). Most FAIL rows are followed by an "ok" row named "... fails when ..." or "... passes ...", which reads as a deliberate negative probe. This was not verified for every row, and hb:positive_control was not explained.
Not run in part b: tests/arch_score.py and tests/ha_contract.py were scoped out (no changed file in their closure); tests/layout.py ran as run_always (MODE REPORT, exit 0).

Not in part b: stress, claims-only env_drift, the instrument self-tests, and the closures job.
TOKENS input_tokens=118 output_tokens=24594 cache_creation_input_tokens=122125 cache_read_input_tokens=3336204 turns=59
METER started=2026-12-23T11:40:22Z finished=2026-12-23T12:13:08Z wall_s=1966 logs_bytes=436536 model=withheld
