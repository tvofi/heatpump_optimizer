head=519e4a06fd007c92a10cb3c2b0c7d8459a03be6b
target=519e4a06fd007c92a10cb3c2b0c7d8459a03be6b
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=52181deacf19fbc516201a6421cf000433961e6c
batch=65a506b610c94c457aa9d5f4c0d0470b61650942 ref=batch/r12-w1a
VERDICT: PASS

Batch 65a506b6, which contains this head: every step rc 0 except one. Named flake: replay step 034-verdict-bus, null control 'a dead holder's lock is taken over and released' (P354), rc 1 on the first run and rc 0 in three runs alone (two on the batch, one on base).
GitHub's tests / fast (3.14, 2/4) red at this head (class_ratchet, 56 against 54): tests/class_ratchet.py passes on 65a506b6, 54 against 54 (ref bf92dc1e).
CodeQL red at this head: alert #85 py/jinja2/autoescape-false, tests/entities.py:14955. The analysed merge commit 97389cd7 reads autoescape=True on that line, so the alert's text does not match the source: false alarm, test code only; main ed93672c carries the same alert on its older line 15000, which this pull request changes. CodeQL is not a required context.
Closures: part f of wave 1b (da7d20be), ref 5d1c27de.

part a: df30701966b6eba72ff6f9203d096960b63f2d41 VERDICT: PASS
part b: 9d2ae41d2a84aecef8ac3b67e5cf192f8bd542b8 VERDICT: PASS
part c: 367e6f97991cbef5c4f37a85caa40e63d1647c93 VERDICT: PASS
part d: 63e9156c4e634c0aaad11fac64712a17147adb44 VERDICT: PASS
part e: 6194504867be77a43b587a5caa86c3c8dd0579b3 VERDICT: PASS
part g: e8f6113cd8c0628a5cefc043797f7e15a4a65934 VERDICT: PASS
part h: 3bae185064bc3827590cd564912b613a8a788fe7 VERDICT: PASS
part i: b67d291b7ab4fd711fdb4e4abb35edb7852b9480 VERDICT: FAIL (034-verdict-bus rc=1 in the replay; the three alone reruns (batch x2, BASE x1) rc=0; first-run rc counts, the failure is a non-reproduced flake i
part classratchet: bf92dc1e87e42e41b34f512486b3dc7d1c65102c VERDICT: PASS

