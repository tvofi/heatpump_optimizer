INCOMPLETE
Review of the finished pieces on top of 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d. Diffs read, trial join made, whole runs under way.

- closeout.py: take bf5863b844's file whole; it already holds everything 3321d46ddb has there.
- thermal_learning.py `_load_folds`: take 0675061164's line; tests/guard_pins.py: keep both sides (new functions and their calls in main()).
- 6299060a26 against 3321d46ddb: seven catalogues (`pump_duty_mode`) and docs/configuration.md must be combined by hand, neither side whole.

Found so far:
- **features.py still stops with all pieces joined.** 7175ebbb1d repairs the second `_flow_target` stand-in; a third, `_rt_baseline` (tests/features.py:77964), has no `params` either and stops the script there. Needs `params=None` as well.
- The cap on the power-feedback loop (houses finding 4) is still removable unseen: no piece repairs it.
- Every ledger pin's mutant tried so far dies (out/join-pinmut.txt, out/277b-mut.txt).

Joined head 334ce79f4bf806cb2a06706be468c03bba2ca99c, first reading:
- **277b32a5ae and 7175ebbb1d are not in it.** The 25 checks of `_r12_batch_e_kill36_pins` and `_r12_batch_e_v13_pins` are still never called; the parity pin still compares at 4.3 kW; the stale room and outdoor readings are still unpinned; the docstring of emitter_learning.py is the old one. (The second and third stand-ins of features.py are repaired there by another commit.)
- Everything else of the pieces is there, line for line; both clauses of `pump_duty_mode` stand in all seven catalogues.
- The third stand-in named above is repaired there.

Head 960fe257160de808328b51f3c9435e398dc3452e, so far:
- **BLOCK: `python3 tests/class_ratchet.py` is red (rc 1), and was at 3321d46ddb.** `N-silent-zero: seams=53 above its recorded 52 (#3758)`. The new seam is `valve_store.py:1587`, `ValveCurveShift.loop_ready`: `if self.warm_until_h is not None:` with a nested `return False`, "None passes". It is green at 6299060a26 (base e6494df9f1).
- dfa3b8568c kills the mutant of the power-feedback cap; both missing pieces are in and their mutants die.
