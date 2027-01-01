# D1-s2-71: a save during startup empties a store

`QuarantiningStore.async_save` takes a function and calls it after the read in flight has landed; the savers hand over the function in place of the finished document. A save from inside a load still does not wait. This is the form ADR-R13-010 of the plan decides.

## Ran

- `RACE.py`, beside this note, from the repository root: a save during the startup read, for two of the ten savers. On main both lose what was stored (`night_before` empty, `notifier_kept False`); with the patch both keep it.
- `tests/finite_boundary.py` 167, `tests/features_actuation.py` 743, `tests/features_cycle.py` 105, `tests/features_surface.py` 1479: pass.
- **Not run:** the finder's own harness, `D1/s2-twin/h_m2_races.py`. It was not found on origin.

## Left for the fixer

The other eight savers, each with the same race. In `legionella.py` and `tank_memory.py` the document is now built later than the flags beside it: check `_unsaved` and `_switch_saved`. Savers that build their data before `save_held` (`boost.py`: hybrid flags, room source) are not in the patch. `async_save`'s text claims today a property it does not hold; correct it.

## Base and use

Made on main `080843615d9`. Apply with `git apply -p0 PATCH.diff`. It is a prototype: it was written to measure, it has no new test and no review. The fixer writes the failing test first and owns the final form.

Not run for any of the five: `tests/features.py`, the full suite, `tests/structure.py` and the budgets, closures, mutation, hassfest, a real Home Assistant.
