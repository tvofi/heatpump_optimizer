# D17-s2-01: a radiator loop's reading stops the heating

A house with radiators below and floor heating above, with the sensor in the radiator loop as the help text says: the hot water is read as a warm floor and the plan stops heating.

**Ruled by the orchestrating session on 1 January:** where the house's own words cannot tell which loop the sensor sits in, the reading is not used and the plan is as without the sensor. **The pull request names the reversed checks.**

## Ran

- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/loop_return.py` (harness on `refs/heads/handoff/audit-r13-find-B13`): `two_zone_38C_kwh` 0.00 on main, 16.54 with the patch, the same as without a sensor. The mirrored house (floor below, radiators above) stays at 21.28.
- `tests/features_cycle.py` 105 and `tests/features_inputs.py` 414: pass.
- **Three checks fail, and are the reversed ones:**
  - `tests/features_model.py`: "where only the upper floor has a slab, the floor return is that slab's reading, and it is the house's slab" (from commit 93c605da0c5)
  - `tests/guard_pins.py`: "R12-BATCH-E-V6 ... update_slab"
  - `tests/guard_pins.py`: "R12-BATCH-E-A ... read_fields ..."

## Left for the fixer

Changing `read_fields` alone crashes the first cycle (KeyError in `slab_keep.async_first_seed`); the second part of the patch is for that. The help text in six languages should say that the reading is not used in such a house. A house whose sensor does sit in the upper floor's loop loses the reading until the form asks; say so in the release note.

## Base and use

Made on main `080843615d9`. Apply with `git apply -p0 PATCH.diff`. It is a prototype: it was written to measure, it has no new test and no review. The fixer writes the failing test first and owns the final form.

Not run for any of the five: `tests/features.py`, the full suite, `tests/structure.py` and the budgets, closures, mutation, hassfest, a real Home Assistant.
