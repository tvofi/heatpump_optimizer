VERDICT: NOT RUN
head=663c82dd84f4ed1196b5969c27a4129339192082
target=663c82dd84f4ed1196b5969c27a4129339192082
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=0c1dc111a8b91e719129e5495f5bc0cc1ed5f86a
part=d
run.sh(HPO_FAST_SHARD=4/6, GATE_SCOPE=auto) rc=0 seconds=1090
NOT RUN: tests/layout.py -- scoped out by GATE_SCOPE=auto ("no changed file is in its measured closure"); this shard did not run it.
MODE: SCOPED -- 43 script(s) run, 1 scoped out.
SHARD: 4/6
10 TEST SCRIPT(S) PASSED; 1 SCOPED OUT AND NOT RUN.
Note: the earlier push of this ref wrote VERDICT: PASS; that was wrong because a NOT RUN step is never PASS. This commit corrects it.
