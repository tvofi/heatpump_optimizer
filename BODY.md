## Re-cut

Round 7 repair on top of `2c4d51f60e0283d16a77a14e8c31b80d39da5e40` (base commits kept; no merge of `main` and no newer D2 head, per coordinator ruling 5 of 26 Dec).

- **Finding 1 (ruling 1).** `running_cycle.judge()` now takes required `margin_k: float` and checks `peak < target - margin_k`, fed by shared `legionella_notices.credit_margin_k(config)` (`CREDIT_HOLD_MARGIN_K`, 0.5 K, with free disinfection; `CREDIT_INSTANT_MARGIN_K`, 1.0 K, without; no new constant). `OffStepNotice.check` reuses `credit_margin_k(config)`, paying for the added lines inside `LegionellaGuard` (`class_excess_loc 15525 <= 15525`). The old check pinning 1.0 K unconditionally in `tests/features_dhw.py` (`_r12_close`) is rewritten with the reason and now covers 59.0, 59.2, 59.4, and 59.5 °C plus whole-degree and half-degree sensors.
- **Max outlet below cycle temperature (ruling 2).** When `heat_pump_max_outlet_temp` (`ThermalParameters.pump_max_outlet_c`) is strictly below `target - margin_k` and `cause != "programme_off"`, `running_cycle._outlet_capped()` makes `judge()` return `stalled=True` and `notice="max_outlet"` (one attempt, then the ordinary interval). `legionella_notices.unreachable()` adds placeholder `max_outlet` when `cause == "max_outlet"`. Translation key `dhw_legionella_unreachable_max_outlet` names `{reached}`, `{target}`, and `{max_outlet}` in `strings.json` and all six translation files (`da`, `de`, `en`, `fi`, `nb`, `sv`), documented in `README.md` (`## Troubleshooting`) and listed in `tests/doc_claims.py` `SURFACE_EXEMPT`. Closed-loop 7-day run (`week: max outlet 57, disinfection on`, 168 h): `attempts: 1`, `notice: "dhw_legionella_unreachable_max_outlet"`, `hot_min: 859`, `space_min: 8645`, `peak: 57.0`, `water_short: 4.48`, `missed_in: 0.58`, `missed_out: 3.89`, `room_under: 9.94`, `room_min: 18.27`, `room_avg: 19.34`, `plan: e8a0cc56`.
- **Finding 3 (ruling 3).** `dev/audit/harnesses/disinfection_guarded.py` now zeroes `space_power_schedule[k]` on held steps and measures per-step `store_step` refusal (via `_combi_flux_beside` / `simulate_dhw_step`) so held hot-water electricity is billed only for what the store takes (less outlet cap and refusal). Measured on row `53` (`8 on 16 53`): `ref=0.000` on all 7 held steps (`q=50..56`, `T=51.13->59.89`, `top=60.0`), so `even_taken == even_full == 93.227` (`93.23` vs D2 `92.91`). The `+0.32` difference **stays**: the store absorbs all `6.00 kW` on those held steps while the plan kept `orig_hot + orig_sp` slightly under `6.00` (5.82, 5.92, 5.68, 5.92, 5.77, 6.00, 6.00) and scheduled `orig_sp=6.00` on `q=55`, and `even` prices `left` at the life's mean price and `compute_cop_dhw(mean_outdoor, store_end)` rather than the cycle hour's `px=1.550`.
- **Finding 4 (ruling 4).** Every missing D12 install combination is either run in `disinfection_cycle.py` or anchored to the code line leaving it on D2's behaviour:
  - `tank_in_tank combi store` (6 h): credited `68` min, `attempts: 0`, `hot_min: 160`, `water_short: 0.0`, `room_under: 0.56`
  - `smart_read mixing` (6 h): credited `68` min, `attempts: 0`, `hot_min: 68`, `water_short: 0.0`, `room_under: 0.0`
  - `duty mode observe` (6 h): credited `68` min, `attempts: 0`, `hot_min: 68`, `water_short: 0.0`, `room_under: 0.0`; `pump_arbiter.py` returns at `if mode != DUTY_CONTROL ...: return` without writing
  - `duty mode off` (6 h): credited `68` min, `attempts: 0`, `hot_min: 68`, `water_short: 0.0`, `room_under: 0.0`; `pump_arbiter.py` returns at `if mode == DUTY_OFF: release_listeners(coord); return` before `_step_duty` / `_observe` / writes
  - `cooling season, 30 C` (6 h): credited `68` min, `attempts: 0`, `hot_min: 68`, `space_min: 0`, `water_short: 0.0`, `room_under: 0.0`
  - `no tank sensor, hot water on` (6 h): `credited: null`, `attempts: 1`, `notice: "dhw_legionella_unverified"`, `hot_min: 35`, `peak: 56.4`; `legionella.py` `_has_probe()` returns `False`, so `watch_tank`, `async_track_cycle`, and `holding` never hold and `running_cycle.judge()` spaces by the whole interval with `unverified` (same as D2)
  - `slab_shunt`: not selectable (`topology.py` sets `selectable=False`, "not selectable: no model variant exists yet"; `services.py` refuses it; pinned in `tests/generality_matrix.py`)
  - `two_tank_4way`: 1-solve timed at `101.51 s` (2 h closed loop exceeded the 10-minute command limit); `legionella.py` and `running_cycle.py` do not branch on `topology_layout == "two_tank_4way"` (same cycle guard path as `wood coil in tank`)
- **Finding 5 (ruling 5).** No merge of `main` and no newer D2 head.
- **Finding 6 (ruling 6).** Outside this group's repair scope; both 7-day `-12 C` arms were re-run after repair 1 (`168 h`):
  - `week: tops out at 57, taps` (disinfection on): `attempts: 1`, `notice: "dhw_legionella_unreachable_stopped"`, `hot_min: 971`, `space_min: 8530`, `peak: 57.0`, `water_short: 14.0`, `missed_in: 1.17`, `missed_out: 12.83`, `water_short_days: [2.8, 4.3, 0.4, 1.5, 0.7, 4.4, 0.0]`, `room_under: 7.54`, `room_min: 18.38`, `room_avg: 19.32`, `plan: ce0f0341` (vs review 6 draw 0: `1.14 / 12.60`)
  - `week, disinfection off: taps`: `attempts: 0`, `notice: null`, `hot_min: 763`, `space_min: 8621`, `peak: 56.8`, `water_short: 18.15`, `missed_in: 0.69`, `missed_out: 17.46`, `water_short_days: [4.4, 5.4, 0.9, 1.1, 1.9, 2.0, 2.3]`, `room_under: 9.33`, `room_min: 18.36`, `room_avg: 19.37`, `plan: 1eeea091` (vs review 6 draw 0: `0.68 / 17.17`)

## Head

cd29bc73e965740c809f062f37530d6ad6dfc6fe

Measured on top of `2c4d51f60e0283d16a77a14e8c31b80d39da5e40` (merge base with `origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0` is `959b258ff49d51b2a8e3d45f9c74910b8077b85f`).

## Mutation proof

Hand mutations against `custom_components/heatpump_optimizer/running_cycle.py` (head unmutated: `rc=0 GREEN`):

- `159 CMP_BOUND` (`peak < threshold` -> `peak <= threshold`): `rc=1 AssertionError: 59.5 not short`
- `141 CMP_BOUND` (`outlet_limit_c < threshold_c` -> `outlet_limit_c <= threshold_c`): `rc=1 AssertionError: max_out 59.5`
- `196 CONST_SWAP` (`stalled=True` -> `stalled=False`): `rc=1 AssertionError: max_out 57`
- `REVERT margin_k to 1.0` (`threshold = target - margin_k` -> `threshold = target - 1.0`): `rc=1 AssertionError: 59.4 short`
- `195 GUARD_OFF` (`if _outlet_capped(...)` -> `if False:`): `rc=1 AssertionError: max_out 57`

Note: `tools/audit/seat/mutant_run.py --probe --diff 2c4d51f60e0283d16a77a14e8c31b80d39da5e40...HEAD --mutant 'custom_components/heatpump_optimizer/legionella.py:774 LINE_REVERT'` with an inline `-c` probe returned `VACUOUS` (`rule A` requires a tracked test file changed by the diff); `tests/features_dhw.py` covers all assertions above and passed `225/225` (exceeded the 60 s per-mutant timeout under shared CPU load).

## Null control

- Instant credit (`free=False`, margin 1.0 K): `58.9` is short (`dhw_legionella_unreachable_moved`), `59.0` is not short (`None`).
- Free disinfection (`free=True`, margin 0.5 K): `59.5` is not short (`bound` records `attempt_stalled=False`, no unreachable notice; `cut_off` records no notice).
- `heat_pump_max_outlet_temp` at `59.5` and `60.0` (with `free=True`, target `60.0`): 7 attempts in 7 days and `dhw_legionella_unreachable` (not `max_outlet`).
- `cut_off` with `heat_pump_max_outlet_temp = 57.0`: records no attempt (`attempt=None`, `dhw_legionella_unreachable_moved`).
- Before repair (at `2c4d51f6`): `max_outlet 57 unshown` returned `(True, False, [('dhw_legionella_unreachable', '53.0', None)])`, and `59.0`/`59.2`/`59.4` did not register as short under free disinfection.

## Figures

- `tests/features_dhw.py`: `ALL 225 FEATURE CHECKS (DHW SEAM) PASSED` (after propagating `pump_max_outlet_c` onto `rig.params` in `_r12_close` and `_r12_max_outlet_week`; first run was 224/225).
- `tests/structure.py`: `class_excess_loc 15525 <= 15525`, zero `FAIL` or `BREACHED` lines.
- `tests/class_ratchet.py`: `RESULT classes=27 controls_run=25 void=1 failed=0`.
- `tests/comment_ratchet.py`: `RESULT base=959b258ff49d files=260 long_units_base=2222 long_units_head=2215`, `comment_ratchet: OK`.
- `dev/audit/harnesses/disinfection_cycle.py --hours 54 --jobs 2 --only "tops out at 59.0,tops out at 59.4"`:
  - `59.0`: `attempts=1`, `notice=dhw_legionella_unreachable_stopped`, `hot_min=231`, `peak=59.0`, `water_short=0.76`, `missed_in=0.0`, `room_under=4.02`
  - `59.4`: `attempts=1`, `notice=dhw_legionella_unreachable_stopped`, `hot_min=234`, `peak=59.4`, `water_short=0.55`, `missed_in=0.0`, `room_under=3.84`
- `dev/audit/harnesses/disinfection_cycle.py --hours 36 --jobs 1 --only "tops out at 59.2"`:
  - `59.2`: `attempts=1`, `notice=dhw_legionella_unreachable_stopped`, `hot_min=199`, `peak=59.2`, `water_short=1.59`, `missed_in=0.0`, `room_under=3.15`
- `dev/audit/harnesses/disinfection_cycle.py --hours 36 --jobs 2 --only "whole deg sensor,half deg sensor"`:
  - `59.2, whole deg sensor`: `attempts=1`, `notice=dhw_legionella_unreachable_stopped`, `hot_min=242`, `peak=59.2`, `water_short=1.5`, `missed_in=0.0`, `room_under=0.98`
  - `59.2, half deg sensor`: `attempts=1`, `notice=dhw_legionella_unreachable_stopped`, `hot_min=224`, `peak=59.2`, `water_short=1.09`, `missed_in=0.0`, `room_under=2.09`
- `dev/audit/harnesses/disinfection_cycle.py --hours 168 --jobs 1 --only "max outlet 57"`:
  - `week: max outlet 57, disinfection on`: `attempts=1`, `notice=dhw_legionella_unreachable_max_outlet`, `hot_min=859`, `space_min=8645`, `peak=57.0`, `water_short=4.48`, `missed_in=0.58`, `missed_out=3.89`, `water_short_days=[0.6, 1.0, 0.0, 1.0, 0.7, 1.2, 0.0]`, `room_under=9.94`, `room_min=18.27`, `room_avg=19.34`, `plan=e8a0cc56`, `s=2439`
- `dev/audit/harnesses/disinfection_cycle.py` (168 h, Finding 6 both arms, `-12 C`):
  - `week: tops out at 57, taps`: `attempts=1`, `notice=dhw_legionella_unreachable_stopped`, `hot_min=971`, `space_min=8530`, `peak=57.0`, `water_short=14.0`, `missed_in=1.17`, `missed_out=12.83`, `water_short_days=[2.8, 4.3, 0.4, 1.5, 0.7, 4.4, 0.0]`, `room_under=7.54`, `room_min=18.38`, `room_avg=19.32`, `plan=ce0f0341`, `s=2375`
  - `week, disinfection off: taps`: `attempts=0`, `notice=null`, `hot_min=763`, `space_min=8621`, `peak=56.8`, `water_short=18.15`, `missed_in=0.69`, `missed_out=17.46`, `water_short_days=[4.4, 5.4, 0.9, 1.1, 1.9, 2.0, 2.3]`, `room_under=9.33`, `room_min=18.36`, `room_avg=19.37`, `plan=1eeea091`, `s=2363`
- `dev/audit/harnesses/disinfection_cycle.py --hours 6` (Finding 4 rows):
  - `tank_in_tank combi store`: `credited=68`, `attempts=0`, `hot_min=160`, `space_min=125`, `peak=63.0`, `water_short=0.0`, `room_under=0.56`
  - `smart_read mixing`: `credited=68`, `attempts=0`, `hot_min=68`, `space_min=292`, `peak=63.0`, `water_short=0.0`, `room_under=0.0`
  - `duty mode observe`: `credited=68`, `attempts=0`, `hot_min=68`, `space_min=256`, `peak=63.0`, `water_short=0.0`, `room_under=0.0`
  - `duty mode off`: `credited=68`, `attempts=0`, `hot_min=68`, `space_min=256`, `peak=63.0`, `water_short=0.0`, `room_under=0.0`
  - `cooling season, 30 C`: `credited=68`, `attempts=0`, `hot_min=68`, `space_min=0`, `peak=63.0`, `water_short=0.0`, `room_under=0.0`
  - `no tank sensor, hot water on`: `credited=null`, `attempts=1`, `notice=dhw_legionella_unverified`, `hot_min=35`, `space_min=267`, `peak=56.4`, `water_short=0.0`, `room_under=0.0`
- Finding 3 row `53` (`8 on 16 53`, comparing full vs taken): `credited_h=14.25`, `top=60.0`, `n_held=7`, `ref=0.000` on all 7 held steps, `kwh_full=kwh_taken=90.483`, `bill_full=bill_taken=143.337`, `left=45.683`, `even_full=even_taken=93.227`.
- Stale pins dropped: `tests/mutation_ledger/killed_by/running_cycle.py/judge.BOOLOP.d5bd5493.json`, `tests/mutation_ledger/killed_by/running_cycle.py/judge.CMP_BOUND.d5bd5493.json`.
- `prepr.sh` step 3f10 (`scopes_ledger_line`): `D5 s2 holds 4559 units (max 4500)` (`rc=1`) at both `2c4d51f6` and `HEAD` (`+0` units from this delta); `69b4891c` does not apply on this tree because `tools/release/**` is already in D5 `s1`, not `s2`. No scope edit was made.

## Raise justification

Payments tried: this round (`2c4d51f6...cd29bc73e965`) did not modify `tests/features_frozen_budgets.json`; the flagged `spans` difference (dropping `"R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on"` and lowering `lines` `105945 -> 105878`) is pre-existing on `959b258ff49d...2c4d51f6`. Inside `LegionellaGuard`, this round reused `credit_margin_k(config)` in `OffStepNotice.check` to hold `class_excess_loc 15525 <= 15525`.

Architecture score: unmeasured on `959b258ff49d...cd29bc73e965` (`tools/audit/archscore/score.py --diff 959b258ff49d cd29bc73e965` was stopped after 20 min / 5.58 GB RSS inside `hub_solve_writes` -> `common.py` `Engine._returns` over pre-existing `zone_groups:sum_groups`, `valve_store:*`, and `optimizer:_shipped_and_received`; all other 15 metrics completed in 2-45 s).

## Red checks

- `budget-raise-gate` (`tests/features_frozen_budgets.json: spans` changed relative to `959b258ff49d`): pre-existing on `2c4d51f6` (`2c4d51f6...HEAD` does not edit `tests/features_frozen_budgets.json`). No cheaper detector than `budget_raise_gate.py` exists for flagging removed `spans` entries.
- `governance / wave-script` (`AGREEMENT UNMERGED: HEAD does not merge into d8f38327b872`): pre-existing conflict with `main`; coordinator ruling 5 forbids merging `main` now.
- `tests / closures` (`UNDER-SCOPED custom_components/heatpump_optimizer/published_plan.py`): pre-existing on `2c4d51f6` (owner ruling skips closures locally via `PREPR_SKIP_CLOSURES=1`).
- `prepr` step 3f10 (`D5 s2 holds 4559 units (max 4500)`): pre-existing on `2c4d51f6`; `69b4891c` does not apply (`tools/release/**` is already in D5 `s1`).
- `ledger` stale pins on `running_cycle.py:judge` (`d5bd5493`): repaired in `cd29bc73e965`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
