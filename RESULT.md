head=663c82dd84f4ed1196b5969c27a4129339192082
target=663c82dd84f4ed1196b5969c27a4129339192082
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=0c1dc111a8b91e719129e5495f5bc0cc1ed5f86a
part=g
./tests/run.sh (HPO_FAST_SHARD=5/6) rc=0 seconds=2204
VERDICT: PASS

Environment: PYTHONPATH=tests/hastub; GATE_SCOPE=auto, GATE_SCOPE_BASE and GOLDEN_REF at main; GOLDEN_MODE=drift; HPO_FAST_PLAN as the brief gives it; HPO_CI_EVENT, RUN_PART and SLOW unset. cloud-setup.sh --check: OK.
MODE line (verbatim): MODE: SCOPED -- 43 script(s) run, 1 scoped out.
SHARD line (verbatim): SHARD: 5/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
Summary (verbatim): 15 TEST SCRIPT(S) PASSED; 0 SCOPED OUT AND NOT RUN
Note: 11 lines contain the text FAIL inside passing scripts (debug-bundle negative-case probes a16:debug_inline and a16:debug_capped, in the same script). Each is printed as an ok line of a negative case; the script exits 0.
Note: main was merged into the pinned head (no-edit merge); the branch itself is unchanged.
Note: the red-history check was not read in this box beyond the boxlint line.
