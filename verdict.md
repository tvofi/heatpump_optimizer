Fix review: merge 15307de9520035025aa92764b0a1b3a810a91974

Scope: the whole diff from f452357c7f3f660bd2367f16ba45f03e7cc067bb (31 files, +603/-204): production, tests, docs, closures, budgets and the 14 removed ledger pins, with the body published for this head.

## What was checked

- Own probe, `ev/own_probe.py`, not the fixer's tests, run at the base and at the head. It drives `off_restore` and the space circulation pump directly:

| Case | Base | Head |
|---|---|---|
| D1-s2-08: unusable stored value, pump off | switched on | nothing sent, one warning |
| D16-s3-03: pump off before, cleared from the settings while on | left on, "set it by hand" logged | switched off |
| D16-s3-04: pump moved to an entity that does not read, then a restart | the new pump is commanded with no known state and switched on at Off | the old one restored once, nothing more |
| D6-s6-14: pump reads unknown at the first command | commanded, then switched on at Off | not commanded, nothing sent |
| control: pump on before | returned to on | returned to on |

- D16-s3-05 (night-mode switch) and D6-s6-13 (cold listed room): read against the code paths of Off, unload, removal, disable, a change of duty and cleared windows.
- D6-s1-84: the three docs passages and the two comments say that a Home Assistant stop writes nothing, and the code writes nothing there.
- `python3 tests/closure.py no-copies`: rc 0.
- Budgets: only `module_excess_loc` moves, down, 21169 to 21160. No golden, claim file, version or release note is touched.

## Not run here

pending-ci: gate. Not run: `tests/structure.py` and `tests/features_actuation.py` (started, stopped on an overloaded machine before a result), `tests/entities.py`, `tests/features.py`, `tests/stress.py`, `tests/env_drift.py`, the mutation job, the closure derivation. The body's figures for those are the author's.

## Notes, none blocks

1. A night-mode switch replaced by another in the settings while it is held on: the old one stays on (the body says so). The value kept is per slot, so the new switch is later returned to what the old one read, which the body does not say. Before this change no night-mode switch was returned at all. Carry: dismissed: a rare edit in the held window, and no worse than the base
2. A circulation pump whose entity never reports on or off is no longer scheduled. The docs say it. Carry: dismissed: intended by D6-s6-14 and documented
3. The two red checks the body names in `tests/entities.py` fail at the base too, by the author's figures: the unpinned total, 780 against 779 before this change, and `price_model.series_error` as a log-barrier owner. Carry: dismissed: they belong to the stacked base's landing, not to this diff
4. This head conflicts with `handoff/r12-fix-cycle-lifecycle` in `off_restore.py` and `tests/features_actuation.py`. Whichever lands second needs its resolution read as a delta. Carry: dismissed: handled in the batch's own review
