head=8a63618709fe043498f71d1b6f85c50d6559d277
target=8a63618709fe043498f71d1b6f85c50d6559d277
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=1df804a14ead519c980b682f5b19a7bbc0945816
batch=a19c1343a92f5416c3eb996dfde7bcd195866e54 ref=batch/r12-w2b
VERDICT: PASS

Batch a19c1343, which contains this head.
Part g's one red is #4888's sentence over 40 words in tests/harness_headers.py; with only that sentence split, tests/doc_claims.py passes on the batch tree (part docclaims).
Parts e and i (one sweep): ci-predictor rc 1 is red on the base too (the same 4 FAIL lines). prepr rc 2 (627 passed, 1 failed; base 628/0) is #4888's: the failing arm, inline_walk_line's null control, copies only tests/harness_headers.py into a scratch tree; main, #4878, #4890, #4891, #4893, #4894 and #4895 all hold that file as blob b3629261, and only #4888 changes it (ba50c9d1, +598 lines; the batch holds its older blob f90ec48e). #4888 is out of wave 2b until repaired.
closures: not measured at the batch, f2 running; this pull request's diff can change no closure (reviewer's reading).

part a: 5193ff5dc80a4962964cf3a375321602883c9ec5 VERDICT: PASS
part b: 7436fada8e92675e41670186750710333cb21112 VERDICT: PASS (every rc is 0; tests/entities.py ok 1389s; the runner's own summary reads ALL TEST SCRIPTS PASSED)
part c: 922c4f1a80a2a24920cf4dfaef0b5a8f67444cd2 VERDICT: PASS
part d: 389780430b0d3e752916263d4ca0115f38bd6f21 VERDICT: PASS
part e: e3f0393ae3832b8ad7775c4e9bb60961d65aebda VERDICT: FAIL
part g: 110f02af0ece4883d4d982e2741d21009b9504a5 VERDICT: FAIL
part h: 6a8bdca47274498388ccd89a2b2c58c54e41169c VERDICT: PASS
part docclaims: 37b742fa57e8aa1e66f5e001cbe0b4aaa2ffaafc VERDICT: PASS

