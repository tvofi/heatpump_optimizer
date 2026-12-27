Solver leftovers of removal group P09 (stacked cleanly on repaired P08 head `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` via merge commit `2fdecdbb93`): 5 production files changed, `+25 / -119` lines (`dhw_planner.py` is byte-identical to `f6ffcce2a1`).

| item | what it was | outcome |
|---|---|---|
| M03 | descents on a batch with the supply ceiling lifted, run again under the law where one ends on refused heat (`_Descents`) | removed, with `lockstep.run_in_order`, `_turned` and `evaluations_in_order`, which served only it. The starts now share batches from the first |
| M05b | up to three re-solves around heating no leg serves | one, then what is left is cleared |
| M11 | the buffer-cap repair's own fallback for a plan without hot water | one level for both, padded by the existing `_padded_nonneg`; `_with_buffer_exo` is untouched |
| M22 | the wood tank's coil limit in the plan's own draws (`dhw_coil_debit`) | **restored** (matching `f6ffcce2a1`), with `tests/features_model.py` (`if _plan != _walk:`) and `tests/features_plan.py` (`dt in (0.25, 1.0)`) checks restored |
| C-COP, C-YIELD | the COP column store and the zero sleep | removed |
| M15 | `"buffer" in caps` | already gone at the base |
| **M08** | headroom through the part-load derate | **stays**, unchanged (`decision: orchestrator`, see below) |
| **M01** | every descent's end is a candidate where a start costs | **stays**, unchanged (`decision: orchestrator`, see below) |
| shortfall reading | `dhw_planner.hot_water_gaps` with `SHORTFALL_K` (judge `b752a0e032:VERDICT.md`, note 3) | **deferred** (out of scope for this repair; neither changed nor removed here) |

No rule, constant, threshold or flag is added. `run_once` is untouched. `VERSION`, `custom_components/heatpump_optimizer/manifest.json` and `RELEASE_NOTES.md` are untouched.

**M08 and M01 stay (note 8).** Neither `_committed_ends` nor `_plan_dhw_min_cost` is modified in this branch:
- M08 remains pending orchestrator ruling on hot water gained vs bill cost (prior run: 7 of 24 part-load rows worse beyond both `2 * SE` and draws' SD across 12 price draws, worst `winter_two_zone_dhw` at derate `0.45`, `+0.46 %`).
- M01 remains pending orchestrator ruling (prior run: `wear3_one_shoulder` `+2.98`, `wear1_one_cold` `+0.13` beyond spread in 8 of 8 draws at `loss=1.1`).

**M22 restored (verdict Block 2).** `from .valve_store import dhw_coil_debit`, the docstring, and the `dhw_coil_debit` call inside `DhwPlanner._dhw_planner_draws` are restored identically to `f6ffcce2a1`. `tests/features_model.py:7612` is restored to `if _plan != _walk:` and `tests/features_plan.py:10484-10488` is restored to `dt in (0.25, 1.0)` with indices `(1, 2, 4, 5)`. On the three verdict narrow-window cases (`50 L`, `two_zone=True`, `mixing_valve_mode="manual"`, `buffer_tank_volume=750`, `buffer_max_temperature=70`, `dhw_wood_coil_enabled=True`, `dhw_coil_active=True` asserted), base `f6ffcce2a1` and HEAD both report `overcredit=0.000` and identical `obj`, `breach`, and `dhw_kwh`:
- `50L_d400_15m_w55` (null): `max_raw=20.880`, `obj=102.0526`, `breach=1613.4389`, `dhw_kwh=7.8854`
- `50L_d600_15m_w40`: `max_raw=31.320`, `obj=118.8041`, `breach=46633.7480`, `dhw_kwh=14.9836`
- `50L_d1500_30m_w55`: `max_raw=78.300`, `obj=123.3475`, `breach=307881.4084`, `dhw_kwh=16.9544`

**Followed-plant harness rewritten (verdict Block 1).** `dev/audit/harnesses/r12_simplify_p09.py` no longer delegates to `r12_simplify_p08.followed` or slices `plan.power_schedule[:12]`:
- Enforces `--every` in `[10, 120]` minutes (multiple of 15; default `DEFAULT_OPTIMIZATION_INTERVAL = 30`, 2 steps; max 120 min, 8 steps; never 3 h).
- Uses 48 h thermostat-settled starts via `p08.settled` (combi store reset to `store_c` after settle).
- Passes `dhw_enabled`, `compressor_cycling_cost`, `compressor_modulation` (`"on_off"` / `"modulating"`), and `heat_pump_max_outlet_temp` through the stored dict; `proven()` and `build()` assert every setting is read (`ALL 61 ROWS PROVEN & BUILT OK`).
- Tracks compressor starts via `tm.planned_draws_run(space, water)` and scores each day under the 25 Dec single-number rule (`bill + breach + pull + missed_hot_water + starts * start_price - end_credit`), printing `bill`, `breach`, `missed_hot_water`, `starts`, `min_room`, `min_dhw`, and `loss_scale` separately so missed hot water and hard limits are never traded for money.
- `--rows d12` covers all 73 covering-array rows (single-zone and multi-zone), all 28 `combi_rows()`, `d12l_hot`, `d12l_nohot`, and `d12g_*` overlays (110 rows total).

**Followed-plant results (HEAD `7ff2a197f9` minus base `f6ffcce2a1`; `mhw_d=0.0` and `br_d=0.0` on every row and seed below):**

| interval, loss | row (n seeds) | mean Δ score | 2×SE | sd_base | seed Δs |
|---|---|---:|---:|---:|---|
| 120 min, 1.0 | `clamped_one_mild` (3) | -1.1356 | 0.9881 | 1.4628 | `[-2.0964, -0.8547, -0.4556]` |
| 120 min, 1.0 | `combi_direct_35` (3) | +0.0000 | 0.0000 | 3076.7196 | `[0.0, 0.0, 0.0]` |
| 120 min, 1.0 | `combi_valve_35` (3) | +0.0000 | 0.0000 | 64.1186 | `[0.0, 0.0, 0.0]` |
| 120 min, 1.0 | `dhw_clamped_one_cold` (3) | +0.0000 | 0.0000 | 0.2107 | `[0.0, 0.0, 0.0]` |
| 120 min, 1.0 | `dhw_out35_one_cold` (3) | -0.0131 | 0.0261 | 27718.8233 | `[0.0, -0.0392, 0.0]` |
| 120 min, 1.0 | `dhw_wear1_one_cold` (3) | +0.0000 | 0.0000 | 0.7039 | `[0.0, 0.0, 0.0]` |
| 120 min, 1.0 | `free_two_cold` (3, null) | +0.0000 | 0.0000 | 0.0729 | `[0.0, 0.0, 0.0]` |
| 120 min, 1.0 | `out35_one_cold_nodhw` (12) | +0.1018 | 0.0942 | 0.1617 | `[0.0, 0.4425, 0.0, 0.1672, 0.0, 0.2525, 0.0, 0.0, 0.0, 0.0, 0.3598, 0.0]` |
| 120 min, 1.1 | `clamped_one_mild` (3) | -0.2638 | 1.0663 | 2.5567 | `[-0.2792, 0.6672, -1.1795]` |
| 120 min, 1.1 | `dhw_clamped_one_cold` (3) | +0.0000 | 0.0000 | 0.3403 | `[0.0, 0.0, 0.0]` |
| 120 min, 1.1 | `dhw_out35_one_cold` (3) | +0.0000 | 0.0000 | 27718.7713 | `[0.0, 0.0, 0.0]` |
| 120 min, 1.1 | `dhw_wear1_one_cold` (3) | +0.0000 | 0.0000 | 319.5379 | `[0.0, 0.0, 0.0]` |
| 120 min, 1.1 | `out35_one_cold_nodhw` (3) | -0.0141 | 0.0282 | 0.0584 | `[-0.0423, 0.0, 0.0]` |
| 30 min, 1.0 | `clamped_one_mild` (3) | -0.8261 | 0.8800 | 1.1501 | `[-1.3596, 0.0468, -1.1654]` |
| 30 min, 1.0 | `dhw_clamped_one_cold` (3) | +0.0000 | 0.0000 | 1527.7657 | `[0.0, 0.0, 0.0]` |
| 30 min, 1.0 | `dhw_out35_one_cold` (3) | -0.1903 | 0.1327 | 178.9794 | `[-0.3229, -0.1289, -0.1192]` |
| 30 min, 1.0 | `dhw_wear1_one_cold` (3) | +0.0000 | 0.0000 | 565.8047 | `[0.0, 0.0, 0.0]` |
| 30 min, 1.0 | `out35_one_cold_nodhw` (8) | +0.1517 | 0.1097 | 0.1638 | `[0.0, 0.3841, 0.3049, 0.2335, 0.2329, 0.0, 0.0584, 0.0]` |

Note on `out35_one_cold_nodhw` (M03, `decision: orchestrator`): single-day plan is exact `0.0000` on 12 of 12 seeds (`base=60.1493..60.1499`). In followed-plant runs at `loss=1.0`, HEAD is higher on every non-tie (`5/8` positive, `0/8` negative at 30 min: `mean_d=+0.1517`, `2*SE=0.1097`, `sd_base=0.1638`; `4/12` positive, `0/12` negative at 120 min: `mean_d=+0.1018`, `2*SE=0.0942`, `sd_base=0.1617`). Both clear `2*SE` and both sit below `sd_base`, while `clamped_one_mild` improves (`-1.1356` at 120 min, `-0.8261` at 30 min, `-0.2638` at 120 min `loss=1.1`) and `dhw_out35_one_cold` improves at 30 min (`-0.1903`, `mhw` unchanged). M03 is left removed here pending orchestrator confirmation against the dual-threshold rule.

**D12 matrix (`python3 dev/audit/harnesses/r12_simplify_p09.py --rows d12 --seeds 0`, base `f6ffcce2a1` vs HEAD `7ff2a197f9`).**
- Both trees: `LEVELS 236: reached 47, inert 185, unreached 4; rows 110`. Unreached (4): `layout=slab_shunt` (accepted for no plant), `pump_duty_mode=control|observe|off` (dropped by `execute_row`).
- Same 3 inherited failures on both trees: `d12_02_0` (`opt_fail:savings_oob=178.91`), `d12_50_0` (`opt_fail:savings_oob=100.64`), `d12g_02_0` (`opt_fail:savings_oob=262.00`).
- **107 of 110 rows identical** (`d_obj=0`, `d_mhw=0`, `d_starts=0`), including all 28 combi rows, `d12l_hot`, `d12l_nohot`, and all `d12g_*` overlays.
- **3 single-zone rows moved** (all `two_zone_mode=off`, `mixing_valve_mode=none`), checked over 8 price draws (`seeds 0..7`, `mhw_d=[0.0]*8` on all 3):
  - `d12_01`: `base_mean=38.1809` (`sd=0.0078`), `head_mean=38.1842` (`sd=0.0147`), `mean_d=+0.0033` (`sd_d=0.0119`)
  - `d12_16`: `base_mean=10.0828` (`sd=0.0020`), `head_mean=10.0825` (`sd=0.0016`), `mean_d=-0.0003` (`sd_d=0.0008`)
  - `d12_61`: `base_mean=142.6686` (`sd=1.4137`), `head_mean=142.5614` (`sd=1.1771`), `mean_d=-0.1072` (`sd_d=1.5913`)

## Head

7ff2a197f904a87f45ef767b784b40e92ea490e0

Base `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` (`handoff/r12-simplify-p08`), merged cleanly at `2fdecdbb93` (no rebase).

## Mutation proof

Block 2 temporary package overlay (loaded-file path asserted to point at the overlay copy; mutant drops `dhw_coil_debit` from `DhwPlanner._dhw_planner_draws`):
- `tests/features_model.py:7612` (`if _plan != _walk:`): unmutated `rc=0` (`OK`), mutated `rc=1` (`AssertionError: [(50.0, 12.0, 25.0, 24.444444444444443, 24.536), ...]`)
- `tests/features_plan.py:10484` (`dt in (0.25, 1.0)`, `(1, 2, 4, 5)`): unmutated `rc=0` (`OK`), mutated `rc=1` (`AssertionError: [(7.5, 7.5), (7.5, 7.5), (7.5, 7.5), (7.5, 7.5), (7.5, 9.78), (7.5, 9.78)]`)

Earlier `mutant_run.py --probe` / overlay proofs on unchanged hunks (`duty_legs.py:428 RETURN_DEL`, `optimizer.py:1681 RETURN_DEL`) remain valid against `f6ffcce2a1`.

## Null control

- `free_two_cold` (`every=120, loss=1.0`, 3 seeds): `0.0000` across score, bill, breach, missed hot water, and starts.
- `50L_d400_15m_w55` (wood-coil binding threshold): `overcredit=0.000`, base and HEAD identical.
- `out35_one_cold_nodhw` single-day plan (12 seeds): exact `0.0000` on all 12 seeds.
- `d12` matrix: 107 of 110 rows exact `0.0000`; 3 moved single-zone rows sit inside 8-draw solver noise with `mhw_d=[0.0]*8`.

## Figures

- `git diff --shortstat f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d HEAD -- custom_components/`: `5 files changed, 25 insertions(+), 119 deletions(-)` (`dhw_planner.py`: 0 diff).
- `python3 tests/structure.py`: exit `0` (`STRUCTURE RATCHET PASSED`; `class_excess_loc 15518 <= 15518` matching base `f6ffcce2a1`, `module_excess_loc 19914 <= 19914`, `-36` vs base `19950`).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`: exit `0` (`ok`).
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: exit `0` (`ALL 1320 FEATURE CHECKS (surface) PASSED`).
- `PYTHONPATH=tests/hastub python3 tests/backtest.py`: exit `0` (`ALL 25 BACKTEST CHECKS PASSED`).
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 135 FEATURE CHECKS (DHW SEAM) PASSED` (0 `FAIL` lines; initial tool wait capped at 600 s).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 679 FEATURE CHECKS (MODEL SEAM) PASSED` (exited cleanly past 600 s tool wait cap).
- `PYTHONPATH=tests/hastub python3 tests/optimality.py`: `ALL 116 OPTIMALITY CHECKS PASSED` (exited cleanly past 600 s tool wait cap).
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 589 FEATURE CHECKS (PLAN SEAM) PASSED` (exited cleanly past 600 s tool wait cap).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d --strict`: exit `0`.
- `python3 tests/mutation_table.py --base f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d --max 0`: exit `1` (only the 11 inherited stale pins listed under Red checks).

## Red checks

- `tests/mutation_table.py --base f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d --max 0`: exit `1`, 11 inherited stale pins in untouched files (`fd_gradient.py`: 1, `pump_schedule.py`: 1, `thermal_model.py`: 9); 0 in any P09-touched file.
- `git merge-tree --write-tree origin/main HEAD` (vs `origin/main` `cc12b094e7`, note 5): **exact same 10 conflicting paths** at both base `f6ffcce2a1` and HEAD:
  1. `custom_components/heatpump_optimizer/comfort_floor.py`
  2. `custom_components/heatpump_optimizer/coordinator.py`
  3. `custom_components/heatpump_optimizer/dhw_charges.py`
  4. `custom_components/heatpump_optimizer/early_cutoff.py`
  5. `custom_components/heatpump_optimizer/optimizer.py`
  6. `custom_components/heatpump_optimizer/slot_drivers.py`
  7. `tests/features_cycle.py`
  8. `tests/features_frozen_budgets.json`
  9. `tests/features_model.py`
  10. `tests/features_plan.py`
- Inherited from stack base (unchanged by P09): `published_plan.py` under-scoped on 5 scripts (`backtest.py`, `edge.py`, `optimality.py`, `stress.py`, `validate.py`) and `governance / wave-script AGREEMENT UNMERGED`.
- `tests/structure.py` note: `tests/structure_budgets.json` sets `class_excess_loc` to `15518` (flat vs base `f6ffcce2a1`) and `module_excess_loc` to `19914` (`-36` vs base `19950`) after restoring M22 `dhw_coil_debit`.
- Judge P09 release condition (`at most 37 descents` on a branched solve): inherited from P08 continuation (not worsened here).

## Unpinned sites

- `optimizer.py` 1681 CONST_SWAP (the 0 a result without `nfev` reads): scipy's results always carry it; the default is the base's.
- `optimizer.py` 5231 LINE_REVERT: the old spelling of the same series. Equivalent, which is what a merge claims. 5234 and `dhw_charges.py` 447 LINE_REVERT were not driven: the first is the other half of that merge, the second names a function that is gone.

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
