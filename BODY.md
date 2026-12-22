Group `R12-SEAM-learners-dhw` (`ADR-R12-005`): book hot-water events where they happen.

Closes #4434
Closes #4587
Closes #4647
Closes #4669
Closes #4670
Closes #4726
Closes #4756

- `#4669` (`dhw_learning.py`): anchor `ChargeSettle.classify` on the end of the heated interval (`if heated_interval: self.last_heated_time = now`) and extend settling up to `2.0 * DHW_CHARGE_SETTLE_HOURS` while `_is_falling(...)` sees a drop exceeding standby. Disposition `dhw_learning.py::_is_falling` under `channel_active_kw` (D8-s1-01) in `tests/entities.py`.
- `#4670` (`draw_range.py`, `coordinator.py`, `strings.json`, `translations/{da,de,en,fi,nb,sv}.json`): require live `cfg_min_kw` in `at_running_floor(draw, drawn_kw, cfg_min_kw)`, add `ceiling_contradicted(draw)` and `pump_max_power_reason` key `"contradicted"`, and return `None` from `DrawRange.learned_max_kw` when contradicted.
- `#4587` (`heat_energy.py`, `coordinator.py`): mark unseen mode excursions `UNSEEN` in `ModeDwell`, add `ModeDwell.unseen_within` and `SpanEnergy.unseen`, set `space_kw = None` when `e.unseen`, and refuse COP with `COP_REFUSED_BLENDED` (`blended_duty`). Register `ModeDwell.unseen_within` in `_R11_CL_REGISTRY` (`tests/entities.py`).
- `#4647` (`heat_energy.py`, `coordinator.py`): scale `unplanned_charge` rise threshold by DHW store capacity via `unplanned_charge_rise_k` (`WATER_SPECIFIC_HEAT`, 200 L reference energy `0.232 kWh`, `0.3 K` floor), thread `dhw_store.capacity_kwh_per_c` through `HeatEnergyMeter` and all coordinator callers, register `unplanned_charge_rise_k` and update `unplanned_charge` guard in `_R11_CL_REGISTRY` (`tests/entities.py`), and declare `_thermal_params` on `_Split` in `tests/features.py`.
- `#4434` (`entry_config.py`, `pump_signals.py`, `coordinator.py`): add `heat_pump_dhw_booster_entity` on `EntryConfig`, subscribe via `pump_signals.watch_booster`/`detach_booster` keyed on `entry`, record short between-cycle rising edges without double-counting spanning runs (`claim_cycle_booster_edge`), and replace the stale `_detect_immersion` entry in `tests/features.py` with a comment keeping `features.py` at 106225 lines.
- `#4726` (`tests/features.py`): assert `hourly_profile` restore on `apply_payload` rollback.
- `#4756` (`R12-N-event-misattribution`): `dev/audit/config/bugclasses.json` lists `detector: null` and the class is absent from `dev/audit/config/class_ratchet.json`; seam sweep recorded under `## Figures`.

## Head

843457c21a96f48329e7138a3406fd648a4ba5fc

Rebased cleanly onto `origin/main` (`241d4b36b1f5226c8b6927e47252ba45f3f5770a`). Prework references inspected (`origin/prework/r12/4670`, `origin/prework/r12/4587`) and adapted onto current `origin/main`.

## Mutation proof

Isolated sandbox copy mutants (pre-rebase base `80bd02f88e8a`; `#4726` probe and all test runs re-verified at `241d4b36b1f5`; only `pump_signals.py` shifted -5 lines from `origin/main` removing `PumpSignals.dhw`):

- `#4670` `custom_components/heatpump_optimizer/draw_range.py:520` (`return None if ceiling_contradicted(self) else self._ceiling_median()` -> `return self._ceiling_median()`): `tests/features_dhw.py` rc=1 (`1 of 32 FEATURE CHECKS (DHW SEAM) FAILED`).
- `#4670` `custom_components/heatpump_optimizer/draw_range.py:963` (`keyed = draw.config is not None and draw.config[0] == float(cfg_min_kw)` -> `keyed = draw.config is not None`): `tests/features_dhw.py` rc=1 (`1 of 32 FEATURE CHECKS (DHW SEAM) FAILED`).
- `#4669` `custom_components/heatpump_optimizer/dhw_learning.py:119` (`if heated_interval:` -> `if heating:`): `tests/features_model.py` rc=1 (`1 of 326 FEATURE CHECKS (MODEL SEAM) FAILED`).
- `#4669` `custom_components/heatpump_optimizer/dhw_learning.py:125` (`falling and self.open and elapsed_h <= 2.0 * DHW_CHARGE_SETTLE_HOURS` -> `False`): `tests/features_model.py` rc=1 (`2 of 326 FEATURE CHECKS (MODEL SEAM) FAILED`).
- `#4587` `custom_components/heatpump_optimizer/heat_energy.py:446` (`if e.unseen:` -> `if False:`): `tests/features_inputs.py` rc=1 (`1 of 173 FEATURE CHECKS (inputs) FAILED`: unseen excursion check).
- `#4647` `custom_components/heatpump_optimizer/heat_energy.py:365` (`min(UNPLANNED_CHARGE_RISE_K, UNPLANNED_CHARGE_ENERGY_KWH / capacity_kwh_per_c),` -> `UNPLANNED_CHARGE_RISE_K,`): `tests/features_inputs.py` rc=1 (`2 of 173 FEATURE CHECKS (inputs) FAILED`: `unplanned_charge` scaling and `slab_space_split`/`_interval_measured_heat_kw` 1500 L checks).
- `#4434` `custom_components/heatpump_optimizer/pump_signals.py:651` (656 pre-rebase; `return _booster_flag(old_raw) is False and _booster_flag(new_raw) is True` -> `return False`): `tests/features_inputs.py` rc=1 (`2 of 173 FEATURE CHECKS (inputs) FAILED`: between-cycle rescue booking and `booster_rising_edge`).
- `#4726` `custom_components/heatpump_optimizer/dhw_learning.py:527` (`if isinstance(hourly, list) and len(hourly) == 24:` -> `if False:`): isolated probe at `843457c21a` returned `base rc=0 ok=True h7=3.1698 want7=3.1698 min=0.9057`, `mutant rc=1 ok=False h7=2.5658 want7=3.1698 min=0.2` (pre-rebase `probe.py dhwl510` shifted to line 527: `differs=1`).

## Null control

All 6 issues reproduced on unmodified `origin/main` (`80bd02f88e8a`):

- `#4669`: `tank_fall.py` booked >5% of dip in `8/30` cells per combi type (`external_station`, `internal_coil`, `tank_in_tank`), `worst_booked_share_of_dip=0.873` (`cad5/cad10`, `late20/late25`).
- `#4587`: `k3_C_unseen_charge.py` gave `unseen_mode_noprobe_absorbed_kw=4.000 kW` (`span_space_kw=[3.0, 7.0, 3.0]`, `cop refusal=['None']`); null controls `no_charge_absorbed_kw=0.000`, `seen_mode_noprobe_absorbed_kw=-0.283`, `unseen_mode_probe_absorbed_kw=0.000`.
- `#4670`: `draw_censored.py` gave `censored_store_only=0.300 (1.50)`, `censored_cfg_low=0.300 (1.50)`, `censored_partial=0.360 (1.80)`; `uncensored=1.000 (5.00)`, `censored_cfg_ok=nan (6.00)`, `censored_cfg_low_learned=nan (6.00)`.
- `#4647`: `pc_switch_back.py` gave `no_valve` (x3 combi) `leak_D_pos=0.0866 K (10/64)`, `space_dropped_on_detect=-1.2994 K (38)`; `valve_upper_direct_slab|external_station` `0.0566 K (8/96)`, `space_dropped_on_detect=-1.2088 K (40)`; `internal_coil` `0.0363 K (4/96)`, `space_dropped_on_detect=-1.1820 K (32)`; `tank_in_tank` `0.0314 K (4/96)`, `space_dropped_on_detect=-1.0904 K (32)`; `leak_A/B/C/null=0.000e+00 K` in all 15 cells.
- `#4434`: `b3_booster_runs.py` gave `update_interval=0:30:00; cycles=4; switch_ons=3; rescues_booked=0; spanning_rescues=1`.
- `#4726`: `probe.py dhwl510` gave `base=[0.8913, ..., 3.5, 0.8913] mutant=[0.2053, 0.2, ...] differs=1`.

In-tree null controls passed in `tests/features_dhw.py` (`uncensored`, `one_spike`, `minority_low`, `tolerance_edge`, `lapsed`, `awaiting`, `keyed`, `unset_min`), `tests/features_model.py` (unflagged 5 K drop books >0.8 kWh; on-time controls <=5%), and `tests/features_inputs.py` (flat counter, unmoved `last_changed`, non-live read without excursion, observed DHW dwell, `no_cap_sub1`, `200l_sub1`, `1500l_025_noise`, `1500l_observed`, `1500l_planned_dhw`, missed-event fallback, unconfigured booster slot).

## Figures

Verification commands run at `843457c21a` (or identical production tree on `241d4b36b1f5` prior to commit):

- `tests/features_dhw.py`: rc=0 (`ALL 32 FEATURE CHECKS (DHW SEAM) PASSED`).
- `tests/features_model.py`: rc=0 (`ALL 335 FEATURE CHECKS (MODEL SEAM) PASSED`).
- `tests/features_inputs.py`: rc=0 (`ALL 176 FEATURE CHECKS (inputs) PASSED`).
- `tests/features.py`: full run gave 6487/6488 passed; sole failure was stale `#1523` `_detect_immersion` disposition, replaced with a comment (keeping 106225 lines) and `#1523` block re-verified `ok True`.
- `tests/entities.py`: full run gave 3242/3248 passed; fixed all 3 root causes (`dhw_learning.py::_is_falling` under `channel_active_kw`, `features.py` 106225 lines for laundering null control, `unplanned_charge_rise_k` + `unplanned_charge` guard in `_R11_CL_REGISTRY`), and re-verified all 3 sections (`P2 owners` all ok, `laundering` `lines=106227 manifest=106226 has_lines=True has_spans=True`, `R11 N-confounded-learner barrier` 3/3 ok, `bad=0`).
- `tests/structure.py`: rc=0 (`STRUCTURE RATCHET PASSED`; recorded at `241d4b36b1f5`: `class_excess_loc 16375->16370`, `module_excess_loc 21519->21515`, `seam_cut_total 416->415`).
- `dev/audit/harnesses/features_freeze.py --check`: rc=0 (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
- `tests/env_drift.py --claims-only 241d4b36b1f5226c8b6927e47252ba45f3f5770a`: rc=0 (`claims hygiene: 241d4b36b1f5226c8b6927e47252ba45f3f5770a ok`).
- `tools/audit/archscore/score.py --diff origin/main`: rc=0 (`Architecture score: dS +0.0017 IMPROVES`; `coord_footprint 2515 -> 2512  +0.0017`).
- `tools/pr/ci_predict.py --base origin/main`: rc=0 (56 added unpinned warnings, 18 stale pins on main, no closures/fast/governance/instrument red predicted).

After figures from round-12 finder harnesses (run on identical production logic at `80bd02f88e8a`):

- `#4669` (`tank_fall.py`): `8/30` -> `0/30` cells >5% of dip across all 3 combi types (`worst_booked_share_of_dip 0.873 -> 0.005`); `--disarm` control `12` cells >5%, worst `0.873`.
- `#4587` (`k3_C_unseen_charge.py`): `unseen_mode_noprobe_absorbed_kw 4.000 -> 0.000`, `house_fold_at_charge_span True -> False`, `span_space_kw [3.0, None, 3.0]`, `cop refusal ['blended_duty']`; null controls preserved.
- `#4670` (`draw_censored.py`, ported 3-arg `at_running_floor(draw, drawn, cfg_min)`): `uncensored=1.000 (5.00)`, `censored_cfg_ok=nan (6.00)`, `censored_store_only=nan (6.00, store_n=4)`, `censored_cfg_low=nan (6.00, store_n=12)`, `censored_cfg_low_learned=nan (6.00, store_n=4)`, `censored_partial=nan (6.00, store_n=12)`.
- `#4647` (`pc_switch_back.py`): `no_valve` (x3 combi) `0.0866 K (10/64) -> 0.0289 K (4/64)`, `space_dropped_on_detect=-1.2994 K (44)`; `valve_upper_direct_slab|external_station` `0.0566 K (8/96) -> 0.0000 K (0/96)`, `space_dropped_on_detect=-1.2088 K (48)`; `internal_coil` `0.0363 K (4/96) -> 0.0190 K (2/96)`, `space_dropped_on_detect=-1.1820 K (34)`; `tank_in_tank` `0.0314 K (4/96) -> 0.0105 K (2/96)`, `space_dropped_on_detect=-1.0904 K (34)`; `leak_A/B/C/null=0.000e+00 K`. Residual `no_valve`/`internal_coil`/`tank_in_tank` leaks are below the `0.3 K` probe-noise floor (`storeC` 0.209-0.348 kWh/K) or on non-combi 200-500 L stores.
- `#4434` (`b3_booster_runs.py`): `switch_ons=3`, `rescues_booked=0`, `spanning_rescues=1`. The raw harness's `FakeHass.states.set` emits no `state_listeners` events and advances 30 min without setting `on` between cycles; the event-emitting companion check in `tests/features_inputs.py` books 3 between-cycle rescues and 1 spanning rescue.
- `#4756` (`N-event-misattribution`, `detector: null` in `dev/audit/config/bugclasses.json`): seam sweep (`rg -n "unplanned_charge|UNPLANNED_CHARGE_RISE|dhw_seen|unseen_within|booster_rising_edge|claim_cycle_booster_edge|ChargeSettle\." custom_components/heatpump_optimizer/`): `heat_energy.py` (`#4587` unseen excursion and `#4647` capacity-scaled rise fixed here), `pump_signals.py` (`#4434` booster edge listener and dedup fixed here), `coordinator.py` (all 9 capacity callers and booster wiring updated here), `dhw_learning.py` (`#4669` `ChargeSettle` anchor and falling grace fixed here), `learning_freeze.py` (consumer of `unplanned_charge` bool, no change needed).

## Unpinned sites

- custom_components/heatpump_optimizer/coordinator.py:1028 RETURN_DEL: return heat_energy.meter_of(coord).interval_space_heat_kw(co (mutation-autofix)
- custom_components/heatpump_optimizer/coordinator.py:1227 RETURN_DEL: return learning_freeze.Evidence(unplanned_charge=heat_energy (mutation-autofix)
- custom_components/heatpump_optimizer/coordinator.py:5071 GUARD_OFF: if heat_energy.ran_hot_water((m := heat_energy.meter_of(self (mutation-autofix)
- custom_components/heatpump_optimizer/coordinator.py:8866 GUARD_OFF: if pump_signals.claim_cycle_booster_edge(self.entry, self._p (mutation-autofix)
- custom_components/heatpump_optimizer/dhw_learning.py:119 GUARD_OFF: if heated_interval: (mutation-autofix)
- custom_components/heatpump_optimizer/dhw_learning.py:121 GUARD_OFF: if heated_interval or self.last_heated_time is None: (mutation-autofix)
- custom_components/heatpump_optimizer/dhw_learning.py:124 CMP_BOUND: settling = elapsed_h <= DHW_CHARGE_SETTLE_HOURS or ( (mutation-autofix)
- custom_components/heatpump_optimizer/dhw_learning.py:125 CMP_BOUND: falling and self.open and elapsed_h <= 2.0 * DHW_CHARGE_SETT (mutation-autofix)
- custom_components/heatpump_optimizer/dhw_learning.py:127 RETURN_DEL: return False, settling (mutation-autofix)
- custom_components/heatpump_optimizer/dhw_learning.py:164 GUARD_OFF: if prev_temp is None or prev_time is None: (mutation-autofix)
- custom_components/heatpump_optimizer/dhw_learning.py:168 CMP_BOUND*4: return 0.02 < dt_h <= DHW_COOLING_MAX_SAMPLE_HOURS and drop  (mutation-autofix)
- custom_components/heatpump_optimizer/dhw_learning.py:168 RETURN_DEL: return 0.02 < dt_h <= DHW_COOLING_MAX_SAMPLE_HOURS and drop  (mutation-autofix)
- custom_components/heatpump_optimizer/draw_range.py:520 RETURN_DEL: return None if ceiling_contradicted(self) else self._ceiling (mutation-autofix)
- custom_components/heatpump_optimizer/draw_range.py:963 BOOLOP: keyed = draw.config is not None and draw.config[0] == float( (mutation-autofix)
- custom_components/heatpump_optimizer/draw_range.py:979 CMP_BOUND*2: return sum(1 for d, *_ in draw.ceiling if d > bound) >= CEIL (mutation-autofix)
- custom_components/heatpump_optimizer/draw_range.py:979 RETURN_DEL: return sum(1 for d, *_ in draw.ceiling if d > bound) >= CEIL (mutation-autofix)
- custom_components/heatpump_optimizer/draw_range.py:1409 CMP_BOUND: if samples < CEILING_MIN_SAMPLES: (mutation-autofix)
- custom_components/heatpump_optimizer/draw_range.py:1409 GUARD_OFF: if samples < CEILING_MIN_SAMPLES: (mutation-autofix)
- custom_components/heatpump_optimizer/draw_range.py:1411 RETURN_DEL: return band(cfg_max, "configured", "contradicted" if ceiling (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:78 CONST: UNPLANNED_CHARGE_MIN_RISE_K = 0.3 (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:222 GUARD_OFF: if seg.duty in (None, UNSEEN): (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:233 CMP_BOUND: end = self.segments[i + 1].start if i + 1 < len(self.segment (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:234 GUARD_OFF: if seg.duty == UNSEEN and _after(until, seg.start) and _afte (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:236 RETURN_DEL: return False (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:361 CMP_BOUND: if capacity_kwh_per_c is None or capacity_kwh_per_c <= 0.0: (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:361 GUARD_OFF: if capacity_kwh_per_c is None or capacity_kwh_per_c <= 0.0: (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:365 CLAMP_DROP: min(UNPLANNED_CHARGE_RISE_K, UNPLANNED_CHARGE_ENERGY_KWH / c (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:381 CMP_BOUND: and tank_rise_k is not None and tank_rise_k > unplanned_char (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:446 GUARD_OFF: if e.unseen: (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:451 BOOLOP: elif space_kw is not None and (e.dhw_seen or ran_hot_water(e (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:451 GUARD_OFF: elif space_kw is not None and (e.dhw_seen or ran_hot_water(e (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:609 RETURN_DEL: return unplanned_charge(self.attribution(plan_split), rise,  (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:615 GUARD_OFF: if self.unplanned_charge(plan_split, capacity_kwh_per_c): (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:629 BOOLOP: return a.dhw <= 0.0 < a.space and not self.unplanned_charge( (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:629 CMP_BOUND*2: return a.dhw <= 0.0 < a.space and not self.unplanned_charge( (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:629 RETURN_DEL: return a.dhw <= 0.0 < a.space and not self.unplanned_charge( (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:636 GUARD_OFF: if self.unplanned_charge(plan_split, capacity_kwh_per_c): (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:657 BOOLOP: return plan_split is not None and self.unplanned_charge(plan (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:657 RETURN_DEL: return plan_split is not None and self.unplanned_charge(plan (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:727 BOOLOP: self._unseen |= heat_kwh > last and self.dwell.unseen_within (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:727 CMP_BOUND: self._unseen |= heat_kwh > last and self.dwell.unseen_within (mutation-autofix)
- custom_components/heatpump_optimizer/heat_energy.py:821 BOOLOP: got.refusal or (unaligned if got.elec_kw is None else blende (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:644 GUARD_OFF: if raw is None or str(raw).lower() in ("unknown", "unavailab (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:646 RETURN_DEL: return parse_bool(raw) (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:651 BOOLOP: return _booster_flag(old_raw) is False and _booster_flag(new (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:651 RETURN_DEL: return _booster_flag(old_raw) is False and _booster_flag(new (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:658 GUARD_OFF: if not entity_id or entry in _BOOSTER_UNSUBS: (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:666 GUARD_OFF: if booster_rising_edge(old_raw, new_raw): (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:669 GUARD_OFF: elif _booster_flag(new_raw) is False: (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:679 BOOLOP: if slot is not None and slot[0] is not None: (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:679 GUARD_OFF: if slot is not None and slot[0] is not None: (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:686 GUARD_OFF: if slot is None: (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:688 GUARD_OFF: if dhw_booster is False: (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:690 RETURN_DEL: return False (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:691 BOOLOP: return started and not slot[1] (mutation-autofix)
- custom_components/heatpump_optimizer/pump_signals.py:691 RETURN_DEL: return started and not slot[1] (mutation-autofix)

## Red checks

- `tests / mutation` at 843457c21a96: red by construction on the 56 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
