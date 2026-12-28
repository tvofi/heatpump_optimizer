Fix review: blocked b2bc601a592b5eaab92b3cb46a9743b33cd53911 claims: claimed_drift.txt declares claims-for 11.3.1 on VERSION 11.3.2 (env_drift.py exits 1) with 12 duplicate fixture claims; tests/stress.py shoulder omits room energy (-3.1876 kWh) so both-store net cost fails (4.1364 vs 3.9570)

bus-nonce: db9475a5a1074d34e0ff3b85f5899219

Round: 3 (fourth round owes a re-cut per fix-review.md).
Target head: b2bc601a592b5eaab92b3cb46a9743b33cd53911
Origin main: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Merge base: 4b559714ef6ed1d2aa1876036241ed89a947bfb3
Merge-tree (origin/main vs head): 79119e0968e32971d1bb76cfcbf5afa0f408e6e6 (rc=0, clean)
Role contract diff (merge-base...origin/main -- dev/governance/roles/): empty
VERSION / manifest.json / RELEASE_NOTES.md diff vs merge-base: empty (VERSION=11.3.2)

RESULT verdict=blocked
RESULT head=b2bc601a592b5eaab92b3cb46a9743b33cd53911
RESULT class=claims
RESULT env_drift_rc=1
RESULT structure_rc=0
RESULT guard_pins_rc=0
RESULT guard_pins_passed=667
RESULT physics_metamorphic_rc=0
RESULT physics_metamorphic_passed=38
RESULT ref_privacy_rc=0
RESULT merge_tree_rc=0
RESULT brief_lint_carries_rc=1

## Blocking findings

1. claims: `tests/golden/claimed_drift.txt` declares `# claims-for: 11.3.1` while `VERSION` is `11.3.2` (both merge-base `4b559714ef6ed1d2aa1876036241ed89a947bfb3` and `origin/main` `b1664ef07e3fa44f15db86339a46a1a063e71bfd` carry `# claims-for: 11.3.2`, as does `tests/golden/card_claimed_drift.txt` at HEAD). The merge commit `0e88d7bd94436b677735862d185c0abdfabefc35` reverted the stamp and release summary line from `11.3.2` to `11.3.1`. `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all` exits 1 with `STALE CLAIM FILE` (`ev/env_drift.log`). The file also carries 32 claim lines over 20 unique fixtures (12 duplicate fixture names: `valve_storage_flat_prices`, `everything_on`, `tariff_plus_two_zone`, `valve_storage`, `valve_storage_small_tank`, `valve_storage_smart_write`, `valve_upper_direct_slab`, `winter_two_zone_dhw`, `winter_two_zone_no_dhw`, `wood_coil`, `wood_two_tank`, `wood_two_tank_smart_write`). Re-stamp `claims-for: 11.3.2` per `claim-files.md` and reconcile duplicate entries with live drift against the merge base.

2. harness: `tests/stress.py:6482-6504` (`Economics: shoulder: cheaper than holding the setpoint`) was changed in `b2bc601a59` from `result.predicted_cost < baseline` to subtract a slab-only end-state credit (`slab_credit = (result.slab_temp_trajectory[-1] - base_slab_end) * opt.model.params.slab_thermal_mass / cop_end * float(run["prices"][-1])`). In `shoulder` (`two_zone=False, dhw=False`), the optimizer spends `4.5726` vs thermostat baseline `3.9570` (`+0.6156`), leaves the slab `+1.0455 K` warmer (`dE_slab=+5.2277 kWh`, credit `+1.1178` at `prices[-1]=0.8000`, `cop_end=3.7414`), and leaves the room `-0.3188 K` colder (`21.000` vs `21.319`, `m_room=10.0`, `dE_room=-3.1876 kWh`, debit `-0.6816` at `prices[-1]/cop_end` or `-0.7473` at `_refill_price=0.8000`, `cop_mean=3.4125`). Subtracting only the slab credit passes (`3.4548 < 3.9570`), while crediting both thermal stores (`slab + room`) fails under both valuations: `4.1364 > 3.9570` at `prices[-1]/cop_end` and `4.0943 > 3.9570` at `_refill_price/cop_mean` (`ev/stress_economics.log`, `ev/r3_targeted_checks.log`). In `winter`, `winter_extreme`, and `flat`, both-store net cost stays below baseline (`48.8175 < 88.9623`, `73.1916 < 170.3501`, `76.5795 < 78.2310`). In `shoulder`, `opt` ran steps `82..95` at price `0.8000` where `cop_end=3.7414 > cop_mean=3.4125`, trading electricity for terminal slab heat valued at `p_25/cop_mean`; fix the test accounting to credit both stores symmetrically (or use the optimizer's own settlement basis) and address the underlying `shoulder` cost gap.

## Non-blocking notes

Note: carry-missing: `dev/programme/carries/carry-4451.json`, `carry-4590.json`, and `carry-4658.json` all fail `node tools/policy/brief_lint.mjs` (rc=1, `ev/brief_lint_carries.log`): each issue already has a live roster group (`wave-r12-groups.json R12-SEAM-solver-objective`). Carry: #4451

Note: harness: `tests/features_model.py:10844` and line `10885` still state `"The ratios below were read at 4623d0ed, before the move."` and `"learn the ratio and the count they learned before the move"`, while `b2bc601a59` updated `_ZL_BEFORE` to the exact-step outputs (`1.0: 1.107260193385464`, `0.4: 0.4515042887363098`, `2.7: 2.7876005763289107`; reproduced independently as `2.7876005763289036`, delta `7.1e-15 < 1e-9`; merge-base values were `1.1069252923980226`, `0.45758414492562993`, `2.8191495028540574`). Update the comment and check label to state the exact-step basis. Carry: dismissed: test label/comment inaccuracy without runtime failure

Note: metric-gamed: commit `cb3e6e75548c5f481bd3bb7e9a265ffb50adceae` explicitly trimmed `optimizer.py` docstrings to reduce `module_excess_loc` (`tests/structure.py:4721` sums `tree.body[-1].end_lineno - 2000`, so shortening docstrings lowers the counter without structural improvement; `279da342b0` recorded `18808 -> 18798`, `class_excess_loc 14615 -> 14612`). Most of the reduction versus merge base `4b559714` (`19661 -> 18798`, `15335 -> 14612`) comes from genuine code consolidation, and no budget was raised. Carry: dismissed: structural budget moved down mainly from R12-ONE-ENGINE consolidation; docstring-line sensitivity is an instrument property

Note: other: `custom_components/heatpump_optimizer/sysid.py:399` (`HousePlant.of_params`) matches the merge-base ternary, restores single-group sizing (`capacity=5.0` vs pre-r3 mutant `9.0`), and preserves two-floor (`11.0`) and two-group (`8.0`) sizing. Inherited edge case from `4b559714`: when `len(zone_groups) == 1` and `two_zone_enabled=True`, `several_zones` is `False` so `capacity` evaluates to `upper_floor_thermal_mass + lower_floor_thermal_mass` (`11.0`) rather than `room_thermal_mass` (`5.0`) or `zone_groups[0].thermal_mass_kwh_per_k` (`9.0`). Carry: dismissed: inherited pre-existing ternary, unchanged from merge base 4b559714

Note: harness: `tests/features_model.py`, `tests/stress.py`, and `tests/entities.py` hit the 600s shell command timeout under shared VM CPU contention, and `tests/features_dhw.py` reached line 843/1804 with 0 FAIL lines (`ev/features_dhw_partial.log`) before timeout. All r3-modified checks were executed directly (`ev/r3_targeted_checks.log`) and `py_compile` succeeded for `features_model.py`, `features_dhw.py`, and `stress.py`. Full runs of those four scripts remain owed to CI or an uncontended runner. Carry: dismissed: environmental timeout disclosure, not a code finding

## Verified clean

- `tests/features_model.py:9467-9478` (`D2-s2-04`, joined tanks balance): using `dt_hours=0.0625` is physically sound. `zone_physics.nzone_substeps` returns `4` at `dt=0.25`, `2` at `dt=0.125`, and `1` at `dt=0.0625`. At `dt=0.25`, sub-step tank cooling shifts `marginal_cop` above the opening-state `kw / marginal_cop(0.0, "buffer", b)` used by the test, producing `max_bal=0.310279` (`0` violations of `_pf_ju`). At `dt=0.0625` (one sub-step), `max_bal=3.77476e-15` (`0` violations) (`ev/r3_targeted_checks.log`).
- `custom_components/heatpump_optimizer/sysid.py:399` (`HousePlant.of_params`) mutation check: reverting to `sum(g.thermal_mass_kwh_per_k for g in p.zones)` fails single-group `capacity==5.0` (`9.0`); forcing `room_thermal_mass` fails two-floor `11.0` (`5.0`) and two-group `8.0` (`5.0`) (`ev/r3_targeted_checks.log`).
- `tests/structure.py`: passed (`RC=0`, all 25 budget metrics `<=` `structure_budgets.json`; `ev/structure.log`).
- `tests/guard_pins.py`: passed (`RC=0`, 667/667; `ev/guard_pins.log`).
- `tests/physics_metamorphic.py`: passed (`RC=0`, 38/38; `ev/physics_metamorphic.log`).
- `tools/audit/seat/ref_privacy.py --check`: passed (`RC=0`, 38 files with push site, 14 guarded, 9651 added lines since `4b559714ef6e`, 0 refused; `ev/ref_privacy.log`).
- `VERSION` (`11.3.2`), `manifest.json`, and `RELEASE_NOTES.md` are untouched vs merge base.
- `git merge-tree --write-tree origin/main HEAD`: clean (`79119e0968e32971d1bb76cfcbf5afa0f408e6e6`, `rc=0`).
- `tests/features_model.py:7775-7779`: dropped `floor_weighted_room` assertion corresponds to removal of `floor_weighted_room` across `custom_components/` and `tests/` (0 references remain).
- `tests/coverage_budgets.json` (`pragmas` `10 -> 9`) and `tests/features_frozen_budgets.json` (`lines` `105525 -> 105459`) moved down only.
