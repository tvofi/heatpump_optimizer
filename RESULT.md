INCOMPLETE
Review of the finished pieces on top of 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d. Diffs read, trial join made, whole runs under way.

- closeout.py: take bf5863b844's file whole; it already holds everything 3321d46ddb has there.
- thermal_learning.py `_load_folds`: take 0675061164's line; tests/guard_pins.py: keep both sides (new functions and their calls in main()).
- 6299060a26 against 3321d46ddb: seven catalogues (`pump_duty_mode`) and docs/configuration.md must be combined by hand, neither side whole.

Found so far:
- **features.py still stops with all pieces joined.** 7175ebbb1d repairs the second `_flow_target` stand-in; a third, `_rt_baseline` (tests/features.py:77964), has no `params` either and stops the script there. Needs `params=None` as well.
- The cap on the power-feedback loop (houses finding 4) is still removable unseen: no piece repairs it.
- Every ledger pin's mutant tried so far dies (out/join-pinmut.txt, out/277b-mut.txt).
