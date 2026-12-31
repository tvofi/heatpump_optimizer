# Audit Round 13 — D3-s3-twin Report

- **Dimension**: D3 (Test-suite gaps & unnecessary resource use)
- **Seat**: `D3-s3-twin` (independent twin of `D3-s3`, scope `D3-s3` in `dev/audit/config/scopes.json`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Exposure**: None beyond the task's known-open list (`D3-s1-01`, `D3-s3-02..05`) and the live mutation/closure ledgers read by `tools/audit/enumerate.py d3-sites` and `tests/closure.py`. Paired directory `dev/audit/rounds/round13/D3/s3/` was not read; `gh` was not run.
- **Timing note**: All wall/CPU timings below are `provisional: true` (shared 4-vCPU container, `load1` 2.03–6.36).

## Method & Scope Resolution

Resolved scope at `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` (`check_scopes.py --seat D3-s3`):
- `M1+M5`: **223 files** → **8,764** `d3-sites` across 130 Python files (`killed=8440`, `triaged=298`, `debt:D3-s3=26`, `unrecorded=0`).
- `M2+M3+M4`: **178 files** → **5,813** `d3-sites` across 85 Python files (`killed=5619`, `triaged=176`, `debt:D3-s3=18`, `unrecorded=0`).

The remaining 8 `debt:D3-s3` sites in `M1+M5` (`runs.py` ×7, `valve_store.py:789` ×1) belong to `D3-s4` for M2–M4 and are recorded as leads.

## Findings (`D3-s3-71..75`)

### D3-s3-71 (medium, bug, D3.M1, `class_guess: new`)
`tests/mutation_table.py`'s `CONST` operator silently corrupts scientific-notation literals instead of doubling them:
- `custom_components/heatpump_optimizer/approach.py:47`: `1e-9` → `0.0e-9` (`0.0`, ratio `0.0`).
- `custom_components/heatpump_optimizer/duty_switch.py:101`: `1e6` → `2000000.0e6` (`2e12`, ratio `2000000.0`).
Root cause: `_NUM` stops before `e`, so splicing `repr(round(v*2, 6))` produces valid Python that bypasses the `SyntaxError` fallback, while `round(..., 6)` zeroes values below `2.5e-7`.
Harness: `d3_s3_const_bug.py` (`const_distorted=2` baseline, `0` under `--perturb`).

### D3-s3-72 (medium, bug, D3.M2, `class_guess: new`)
Both `arbiter_record.py:42` (`_STORE_VERSION = 1`) and `duty_switch.py:104` (`STORE_VERSION = 1`) are falsely triaged `equivalent` in `tests/mutation_ledger/survivor_triage/` claiming version bumps change nothing on load:
- Reloading a saved v1 payload with version 2 raises `NotImplementedError` on both stores (`d3_s3_store_version_triage.py --perturb`: `store_version_reload_failures=0` → `2`).
- All 16 other `STORE_VERSION` constants in the package are pinned in `killed_by`.
- Executing the fast closure actually kills both: `arbiter_record.py:42` fails `tests/block_duty.py` (`rc=1`, `30.95 s`, `R11-OUTSIDE-DUTY-LEDGER-KEPT`) and `duty_switch.py:104` fails `tests/features_inputs.py` (`rc=1`, `80.12 s`, weekly snapshot unread-record check).

### D3-s3-73 (low, hygiene, D3.M2, `class_guess: N-instrument-locator`)
`tests/mutation_ledger/survivor_triage/duty_legs.py/@module.CONST.cb770f96.json` is doubly stale:
- It claims `mutation_table.py` emits unparsable `LEG_TOLERANCE_MINUTES = 2e-06e-6`, whereas `inventory()` emits valid `LEG_TOLERANCE_MINUTES = 2e-06`.
- It cites `tests/features_cycle.py` for the `1.5e-6`/`0.5e-6` check, whereas that check lives in `tests/features_surface.py:907` and kills the mutant (`rc=1`, `233.47 s`).
Harness: `d3_s3_duty_legs_stale_triage.py` (`stale_claims=2` → `0`).

### D3-s3-74 (low, hygiene, D3.M1, `class_guess: new`)
`tests/entities.py:17495` executes `R.check("the coordinator publishes the currency for the card", True)` unconditionally, adding a pass row with no assertion.
Harness: `d3_s3_naked_true.py` (`naked_true_checks=1` → `0`).

### D3-s3-75 (medium, hygiene, D3.M5, `class_guess: new`)
Two `tests/closures_recorded/tests/` entries record `rc=1` (`harness_headers.py`: `399.2 s`; `stress.py`: `2826.0 s`). Closure fan-out is wide across `M2+M3+M4`: 72 of 85 Python modules trigger ≥34 of 45 scripts (min 18, max 41), and `class_ratchet.py`, `harness_headers.py`, and `entities.py` carry 646, 646, and 432 `dev/audit/` entries respectively.
Harness: `d3_s3_m5_closures.py` (`closures_recorded_rc_nonzero=2` → `0`).

## D3.M1 Additional Static Findings (recorded for triage)
- Unratcheted `LISTED` operators in `M2+M3+M4`: **122** `EXCEPT_OFF`, **18** `WHILE_OFF` (`d3_s3_m1_m5_audit.py --perturb-unratcheted` moves `m234_sites` `5813 → 5953`, `m234_unrecorded` `0 → 140`).
- Module-level `AnnAssign` numeric uppercase constants missed by `CONST` in `M2+M3+M4`: **13** (including `disinfection.py:84`, `emitters.py:77,711`, `zone_physics.py:52`).
- Static-checker-only `killed_by` pins in `M2+M3+M4`: `tests/typing_ruler.py` (`194` sites in `M1+M5`), `tests/structure.py` (`52` in `M2+M3+M4`, `75` in `M1+M5`).

## D3.M2 / D3.M3 / D3.M4 Pre-screen & Verifier Table (24 candidates)

Fast scripts executed via `d3_s3_prescreen.py`: `boost_duration.py`, `features_cycle.py`, `plan_view.py`, `block_duty.py` (plus `features_surface.py` on `duty_legs.py:43` and `features_inputs.py` on `duty_switch.py:104,101`).

| # | File:Line | Kind | Group | Pre-screen result | M4: Check that killed or should have failed |
|---|---|---|---|---|---|
| 1 | `arbiter_record.py:42` | CONST | extra (triaged equiv) | **KILLED** `tests/block_duty.py` (30.95 s) | `R11-OUTSIDE-DUTY-LEDGER-KEPT` version check |
| 2 | `duty_switch.py:104` | CONST | extra (triaged equiv) | **KILLED** `tests/features_inputs.py` (80.12 s) | Weekly snapshot unread-record check |
| 3 | `boost.py:560` | RETURN_DEL | `debt:D3-s3` | **KILLED** `tests/block_duty.py` (31.21 s) | Space block freeze / settling tail check |
| 4 | `duty_legs.py:43` | CONST | `debt:D3-s3` | **KILLED** `tests/features_surface.py` (233.47 s) | `a leg is short of its minimum by more than a millionth of a minute` (`features_surface.py:907`) |
| 5 | `approach.py:207` | CLAMP_DROP | `debt:D3-s3` | Survived 4 fast scripts | `approach._levels` floor clamp check in `features_plan.py` |
| 6 | `approach.py:47` | CONST | extra (`CONST` bug) | Survived 4 fast scripts | Corrupted `0.0e-9`; re-screen after fixing `CONST` |
| 7 | `duty_switch.py:101` | CONST | extra (`CONST` bug) | Survived 5 fast scripts (+`features_inputs.py`) | Corrupted `2000000.0e6`; re-screen after fixing `CONST` |
| 8 | `boost.py:560` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | Boundary `utc_elapsed_seconds(tail, now) == 0` in `block_duty.py` |
| 9 | `boost.py:590` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | Boundary `utc_elapsed_seconds(end, now) == 0` in `boost_duration.py` |
| 10 | `dhw_learning.py:207` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | `abs(heat.hours - obs.dt_h) == SPAN_CLOSE_ALLOWANCE_H` in `features_dhw.py` |
| 11 | `dhw_learning.py:217` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | `cap * (obs.temp_drop - obs.standby_k) == heat.quantum` in `features_dhw.py` |
| 12 | `dhw_learning.py:229` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | `hours == DHW_COOLING_MAX_SAMPLE_HOURS` in `features_dhw.py` |
| 13 | `dhw_schedule.py:491` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | Zero-length window `end == start` in `_split_wrapping` (`features_dhw.py`) |
| 14 | `dhw_schedule.py:668` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | `_offset_change` DST bisection termination (`dst_checks.py` / `features_dhw.py`; `>=` loops forever) |
| 15 | `draw_range.py:622` | CLAMP_DROP | `debt:D3-s3` | Survived 4 fast scripts | `bottom > top` contradiction clamp in `features_actuation.py` |
| 16 | `draw_range.py:740` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | `len(r) == 4` row compatibility in `DrawRange.from_dict` (`features_actuation.py`) |
| 17 | `draw_range.py:747` (#0) | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | `drawn == RUNNING_FLOOR_KW` filter in `DrawRange.from_dict` |
| 18 | `draw_range.py:747` (#1) | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | `asked == 0.0` filter in `DrawRange.from_dict` |
| 19 | `draw_range.py:870` | BOOLOP | `debt:D3-s3` | Survived 4 fast scripts | Partial non-finite `(written, ceiling)` in `_command_cells` |
| 20 | `thermal_learning.py:1111` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | `observed_cop == 0.1` refusal boundary in `_fold_cop_evidence` |
| 21 | `thermal_learning.py:1111` | GUARD_OFF | `debt:D3-s3` | Survived 4 fast scripts | Non-finite / `<=0.1` `observed_cop` refusal in `_fold_cop_evidence` |
| 22 | `zone_physics.py:292` | CMP_BOUND | `debt:D3-s3` | Survived 4 fast scripts | Exact-bound check in `_unvalved_flows` (`guard_pins.py` / `features_surface.py`) |
| 23 | `zone_groups.py:556` | CMP_BOUND | extra (triaged equiv) | Survived 4 fast scripts | Degenerate `lin == 0, const == 0` guard in `_reanchored_level` |
| 24 | `log_latch.py:108` | BOOLOP | extra (triaged equiv) | Survived 4 fast scripts | Empty-string filter in `_configured` (`features_actuation.py`) |

Top six surviving candidates for quiet-window `GATE_SCOPE=full GOLDEN_MODE=drift` confirmation:
`dhw_schedule.py:668` (infinite loop), `boost.py:560 CMP_BOUND`, `boost.py:590 CMP_BOUND`, `approach.py:207 CLAMP_DROP`, `draw_range.py:622 CLAMP_DROP`, `draw_range.py:870 BOOLOP`.

## D3.M5 Resource Use (`provisional: true`)

Un-traced baseline wall times measured on the shared 4-vCPU container (`load1` 2.31–6.12) vs `tests/closures_recorded/tests/*.json` (strace-recorded total across 45 closure scripts: `18113.5 s`):

| Script | Wall (s) | Recorded (s) | rc | load1 | Note |
|---|---:|---:|---:|---:|---|
| `tests/frontend.py` | 0.18 | 0.1 | 0 | 4.78 | |
| `tests/open_meteo.py` | 0.69 | 0.3 | 0 | 4.78 | |
| `tests/ha_contract.py` | 0.71 | 0.6 | 0 | 4.78 | |
| `tests/solar_alignment.py` | 1.34 | 1.7 | 0 | 5.06 | |
| `tests/boost_duration.py` | 1.41 | 1.7 | 0 | 5.06 | |
| `tests/wood_advisor.py` | 2.00 | 0.8 | 0 | 4.78 | |
| `tests/debug_collect.py` | 3.76 | 3.0 | 0 | 5.06 | |
| `tests/deployment_shape.py` | 7.04 | 3.3 | 0 | 4.97 | |
| `tests/plan_view.py` | 8.71 | 6.2 | 0 | 4.89 | 0 checks / 2 solves (producer script) |
| `tests/features_cycle.py` | 16.56 | 9.5 | 0 | 4.92 | |
| `tests/assistant.py` | 28.51 | 16.4 | 0 | 5.09 | |
| `tests/block_duty.py` | 48.13 | 18.0 | 0 | 5.00 | |
| `tests/manual_plan.py` | 51.26 | 25.9 | 0 | 5.47 | |
| `tests/typing_ruler.py` | 61.82 | 1.0 | 1 | 4.78 | `HPO_TYPING_PYTHON` set in VM env |
| `tests/features_inputs.py` | 79.10 | 114.0 | 0 | 2.39 | |
| `tests/guard_pins.py` | 85.25 | 65.5 | 0 | 6.12 | 1.44 checks/solve static |
| `tests/structure.py` | 111.74 | 63.7 | 1 | 5.47 | ratchet/improvement exit |
| `tests/features_surface.py` | 235.03 | 151.2 | 0 | 2.31 | |
| `tests/features_dhw.py` | >240.12 | 210.0 | 124 | 2.88 | timed out at 240 s |

Static assertions-per-solve highlights: `plan_view.py` (`0/2`, producer), `validate.py` (`0/2`), `guard_pins.py` (`102/71 = 1.44`), `backtest.py` (`12/7 = 1.71`), `optimality.py` (`31/17 = 1.82`), `physics_metamorphic.py` (`33/16 = 2.06`), `features_model.py` (`979/133 = 7.36`), `features_plan.py` (`618/58 = 10.66`).

Ledger-recorded first killers across `D3-s3` `M1+M5` (`8,440` killed sites): top five are `features.py` (2,070), `guard_pins.py` (1,377), `features_surface.py` (826), `config_flow_steps.py` (466), `features_inputs.py` (456). Full kill-overlap matrix (no early stop) was not executed (`C22`, `C23`).

## Non-findings
- Known open `D3-s3-02` still reproduces (`DrawStats.from_dict` zeroes `nan` and `-2.0` `open_kwh` to `0.0`).
- Known open `D3-s3-04` and `D3-s3-05` noted without re-reporting; `D3-s3-03` (`ledger.py`) sits in `D3-s2`.
- `boost.py:560 RETURN_DEL` (`debt:D3-s3`) is now killed by `tests/block_duty.py`.
- `zone_groups.py:556 CMP_BOUND` (`lin <= 0` → `lin < 0`) raises `ZeroDivisionError` only on degenerate `total=0.0, a=1.0`, where baseline `reanchor_zone_losses` resets scale outside `scale_bounds`.
- `tests/typing_ruler.py` `61.82 s`/`rc=1` resulted from `HPO_TYPING_PYTHON` being set in the container environment.
- Other literal-`True` `.check()` calls (`entities.py:22142`, `features.py:68546`, `ha_contract.py:4125`, `backtest.py:253`, `manual_plan.py:252,448`, `typing_ruler.py:744,1019,1117`) are intentional control, no-raise, or `else`-branch checks.
- `tests/closures_recorded/tests/dst_checks.py.json` is intentional (`DRIVEN_BY_OTHERS = {"dst_checks.py": "features.py"}`).

## Unfinished & Leads
- `env_drift.py --all 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` exceeded the 10-minute shell cap (`rc=-1`) under shared load 4.7–6.3; orphaned worktree removed.
- 20 fast-script survivors remain unscreened against the remaining heavy closure scripts and `env_drift.py --all`, owed to the quiet window along with `GATE_SCOPE=full GOLDEN_MODE=drift`.
- `tests/stress.py` (`C21`), full kill-overlap matrix (`C22`, `C23`), and un-traced timings for the remaining 26 of 45 closure scripts remain unrun.
- `C1..C14`, `C17` belong to `D3-s2`; `C15`, `C16` reference absent round-10 `D3-s1` harnesses; `C24..C28` reference unarchived round-12 reports.
- Leads: `D3-s4` (`runs.py:186,188,282,304,370` ×7 and `valve_store.py:789` ×1 `debt:D3-s3` sites), `D3-s2` (`ledger.py` for known-open `D3-s3-03`).

## Harnesses
- `dev/audit/rounds/round13/D3/s3-twin/d3_s3_m1_m5_audit.py`
- `dev/audit/rounds/round13/D3/s3-twin/d3_s3_const_bug.py`
- `dev/audit/rounds/round13/D3/s3-twin/d3_s3_store_version_triage.py`
- `dev/audit/rounds/round13/D3/s3-twin/d3_s3_duty_legs_stale_triage.py`
- `dev/audit/rounds/round13/D3/s3-twin/d3_s3_naked_true.py`
- `dev/audit/rounds/round13/D3/s3-twin/d3_s3_m5_closures.py`
- `dev/audit/rounds/round13/D3/s3-twin/d3_s3_prescreen.py`
