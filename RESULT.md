head=519e4a06fd007c92a10cb3c2b0c7d8459a03be6b
target=519e4a06fd007c92a10cb3c2b0c7d8459a03be6b
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=52181deacf19fbc516201a6421cf000433961e6c
batch=65a506b610c94c457aa9d5f4c0d0470b61650942 ref=batch/r12-w1a
VERDICT: INCOMPLETE, part i of the batch is still running

GitHub at this head: tests / fast (3.14, 2/4) failed in tests/class_ratchet.py, one check: N-swallowed-failure seams_not_carried_not_narrow_parse=56 above its recorded 54.
#4875 changes tests/entities.py (2 lines) and its delivery row only, no production code. gate failed with it; the other jobs of that run were cancelled. The CodeQL check also failed; its cause is with the orchestrator.
Batch 65a506b6, which contains this head: parts a b c d e g h PASS, part i running.
Closures: part f of wave 1b (da7d20be), ref 5d1c27de.

part a: df30701966b6eba72ff6f9203d096960b63f2d41 VERDICT: PASS
part b: 9d2ae41d2a84aecef8ac3b67e5cf192f8bd542b8 VERDICT: PASS
part c: 367e6f97991cbef5c4f37a85caa40e63d1647c93 VERDICT: PASS
part d: 63e9156c4e634c0aaad11fac64712a17147adb44 VERDICT: PASS
part e: 6194504867be77a43b587a5caa86c3c8dd0579b3 VERDICT: PASS
part g: e8f6113cd8c0628a5cefc043797f7e15a4a65934 VERDICT: PASS
part h: 3bae185064bc3827590cd564912b613a8a788fe7 VERDICT: PASS

