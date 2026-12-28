Fix review: blocked 00464d2915d0be7d5b398530c93e30582bb06d1c

bus-nonce: 8d1c4b1f
base: f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf
head: 00464d2915d0be7d5b398530c93e30582bb06d1c
main: 2386678fec1195e252a556ede50afa058df8235b

Conflict resolution:
- `00464d2915d0be7d5b398530c93e30582bb06d1c` is a clean merge commit of `f8c4c917019b` (r4) and `2386678fec11` (`origin/main`).
- `tests/features_frozen_budgets.json` matches `origin/main` with zero diff.
- Zero conflict markers in `tests/features.py` and `tests/features_frozen_budgets.json`.

Checks:
- `structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`).
- `closure.py no-copies`: exit 0 (`closure: no test file defines a symbol production also defines`).
- `guard_pins.py`: exit 1 — `NameError: name 'PLAN_STEP_MINUTES' is not defined` at `custom_components/heatpump_optimizer/duty_switch.py:734` inside `heating_level_kw`.
- `mutation_table.py --scope changed --max 0`: exit 1 — `805 unpinned site(s) against 247 at the ratchet base 2386678fec1195e252a556ede50afa058df8235b, 564 of them added by this diff`.

Blockers:
1. `duty_switch.py:734` raises `NameError: name 'PLAN_STEP_MINUTES' is not defined` during `guard_pins.py` (`_gchv_night_mode_pins`).
2. `mutation_table.py --scope changed --max 0` fails with 805 unpinned sites (vs 247 at base `2386678fec11`).

Note: `PLAN_STEP_MINUTES` import/definition missing in `duty_switch.py:734`. Carry: r12-pr4951-r6
Note: mutation table ratchet shows 564 added unpinned sites vs `origin/main`. Carry: r12-pr4951-r6
