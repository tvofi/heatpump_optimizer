Fix review: blocked 26e105a868c72ce1ec3388c52f7f5dce442eea43
bus-nonce: 93662e41

Reviewed ref: `origin/handoff/r12-pr4962-r5-on-4951r5` @ `26e105a868c72ce1ec3388c52f7f5dce442eea43`

## Blockers
1. `guard_pins.py` exits 1 with `NameError: name 'PLAN_STEP_MINUTES' is not defined` in `custom_components/heatpump_optimizer/duty_switch.py:734` (`heating_level_kw`). See `evidence/guard_pins.tail.log`.
2. `mutation_table.py --scope changed --max 0` exits 1: `MUTATION TABLE REFUSED -- 805 unpinned site(s) against 247 at the ratchet base 2386678fec1195e252a556ede50afa058df8235b, 564 of them added by this diff.` See `evidence/mutation_table.tail.log`.

## Passing Checks
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`).
- `python3 tests/closure.py no-copies`: exit 0 (`closure: no test file defines a symbol production also defines`).

## Notes
Note: `duty_switch.py:734` references `PLAN_STEP_MINUTES` without defining or importing it, crashing `pump_arbiter._step_kw` during `guard_pins.py`. Carry: pr4962-r6
Note: 564 unpinned mutation sites added relative to ratchet base `2386678fec1195e252a556ede50afa058df8235b`. Carry: pr4962-r6
