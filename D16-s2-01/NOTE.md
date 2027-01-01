# D16-s2-01: the compressor keeps the frequency of the step before

**Starts after v12.0.1** (the set-point hotfix), so that a live pump can tell the two changes apart. Rebase first: that hotfix edits `coordinator.py`.

`_commanded_split` asks `space_blocked` and `dhw_blocked`, which know that a mode the optimizer wrote itself blocks nothing. D15-s3-05 is the same lines.

## Ran

- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/freq_split.py` (harness on `refs/heads/handoff/audit-r13-find-B11`): `wrong_minutes_control` 365 of 1410 on main, 0 with the patch; the null control stays 0.
- `tests/features_actuation.py` 743, `tests/features_model.py` 1224, `tests/features_inputs.py` 414, `tests/features_dhw.py` 226, `tests/guard_pins.py` 1221: pass.

## Left for the fixer

The learners read the same figure. No test above drives a mode that follows late or never: replay one day of each and show that learned values do not move the wrong way.

## Base and use

Made on main `080843615d9`. Apply with `git apply -p0 PATCH.diff`. It is a prototype: it was written to measure, it has no new test and no review. The fixer writes the failing test first and owns the final form.

Not run for any of the five: `tests/features.py`, the full suite, `tests/structure.py` and the budgets, closures, mutation, hassfest, a real Home Assistant.
