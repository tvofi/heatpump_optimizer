STATUS: FINAL

# D7 slice 3 of 3: R12 pre-intake finder

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. The seat is `s3` of `dev/audit/config/scopes.json` D7 (index 2, so 2 = k-1 mod 3), with steps **M5, M6 and M8** over `custom_components/heatpump_optimizer/*.py`.
Cells enumerator: `python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 --seat D7-s3` prints universe=128 modules x 3 steps.

Harness paths: each finding's `harness` names `/home/user/out/harness/<file>`, and this commit carries that file at `harness/<file>`. Copy it anywhere and run it from a baseline worktree root with `PYTHONPATH=tests/hastub`.

## Findings: 18

| id | step | severity | class | owning seam |
|---|---|---|---|---|
| D7-k3-1 | M5 | low | hygiene | tests/features_surface.py (scenario checks) for scenario_savings/scenario_offer; tests/features_inputs.py for room_source |
| D7-k3-2 | M5 | low | hygiene | scenario_savings (the money module): one currency_mismatch(declared, feed, factor) helper that scenario_offer calls |
| D7-k3-3 | M6 | low | hygiene | config_flow.HeatPumpOptimizerOptionsFlow class constants; const.PLATFORMS; __init__ package-root facade (_LAZY_ATTRS/_lazy/__getattr__) |
| D7-k3-4 | M6 | low | hygiene | tests/structure.py dead-code census (is_dead_symbol / dead_members / HA_CONVENTION_NAMES) |
| D7-k3-5 | M6 | low | hygiene | climate.HeatPumpOptimizerClimate |
| D7-k3-6 | M8 | medium | bug | const.finite_float (read through inputs.number_reading) |
| D7-k3-7 | M8 | medium | bug | inputs.normalize_power_kw / normalize_energy_kwh / normalize_temperature_c (const unit tables) |
| D7-k3-8 | M8 | low | bug | drift.comparable_ts (with an explicit naive-zone argument, as drift.stored_instant takes) |
| D7-k3-9 | M8 | low | hygiene | inputs.parse_bool |
| D7-k3-10 | M8 | low | hygiene | const.finite_float |
| D7-k3-11 | M8 | medium | bug | thermal_model.delivered_heat_kw / thermal_model.power_for_heat_per_cop_kw |
| D7-k3-12 | M8 | low | bug | narrative.group_by_reason's exact sum (or a shared plan_cost(powers, prices, dt) helper that plan_slots and _build_plan_views call on the unrounded result) |
| D7-k3-13 | M8 | low | bug | heat_price.heat_prices (the price of heat) with wood_fuel.cheaper_steps as the one comparison |
| D7-k3-14 | M8 | low | hygiene | ledger.savings_pct |
| D7-k3-15 | M8 | medium | bug | entry_config.EntryConfig (from_mapping parse table); seams: python3 /home/user/out/harness/M8-D_config_reads.py --enumerate |
| D7-k3-16 | M8 | low | bug | drift.utc_elapsed_seconds; seams: python3 /home/user/out/harness/M8-D_elapsed.py --enumerate |
| D7-k3-17 | M8 | low | bug | drift.utc_step_starts / drift.utc_shift; seams: python3 /home/user/out/harness/M8-D_step_walk.py --enumerate |
| D7-k3-18 | M8 | low | hygiene | drift.stored_instant; seams: python3 /home/user/out/harness/M8-D_stored_instant.py --enumerate |

## Coverage per step (sub-seat)

### M5

```
{
 "enumerator": "git -C /home/user/heatpump_optimizer diff --name-status --diff-filter=A 92d38ecb640bd462f2e19c0814d0f0b7df1ee692 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 -- 'custom_components/*.py'",
 "universe": 33,
 "examined": 33,
 "not_reached": [],
 "redispatched": []
}
```

### M6

```
{
 "enumerator": "ls custom_components/heatpump_optimizer/*.py",
 "universe": 128,
 "examined": 128,
 "not_reached": [],
 "symbols_examined": 6401,
 "note": "All 128 modules parsed; 6401 top-level and class-level symbols classified. Runtime sentinels cover the 7 unreachable symbols only (the reachability census is static for the rest). Limits: real Home Assistant is not run (hastub); HA's reads of the climate flag were checked against the 2025.2.0 and 2025.6.0 wheels' source instead. The member resolver is conservative (an untyped x.n keeps every member named n), so unreachable_total is a lower bound; structure.py's receiver-typed dead_methods is the sharper reading for methods and agrees at 0."
}
```

### M8-B

```
{
 "enumerator": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-B_parse_agreement.py --enumerate",
 "universe": 214,
 "examined": 40,
 "not_reached": [
  "~120 'num' seams that are store from_dict/_stored_* loaders (accuracy, comfort_learning, curve_learning, dhw_*, draw_range, flow_lift, freq_control, tariff, wear, snapshots, price_model._stored_*): stored-payload parsing behind the QuarantiningStore boundary that tests/finite_boundary.py sweeps; not driven here",
  "config-value guarded float() sites (quiet_windows.silent_cap_kw, wood_fuel.wood_fuel_ready, price_model.pull_prices, grid_fee, config_flow): config numbers, not HA state; not driven",
  "naive-zone choice in coordinator._outage_reading / _immersion_dhw_margin (reference zone) vs slab_seed.kept (UTC via utc_elapsed_seconds): read, not driven (writers store aware stamps)",
  "state-age family (inputs.state_age signed vs supply_hold.switch_age None-for-future vs heat_curve._age_s negative by design): differing contracts documented per seam, not driven"
 ],
 "modules_scanned": 128
}
```

### M8-C

```
{
 "enumerator": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-C_physics_money_agreement.py --list   (AST over custom_components/heatpump_optimizer/*.py; prints SEAM <rule> <module:function:line>)",
 "universe": 128,
 "examined": 128,
 "rule_families_examined": [
  "COP law",
  "heat<->power part-load",
  "house UA heat loss",
  "savings percentage",
  "heat price price/COP",
  "planned spend kW*price*dt",
  "Carnot ratio",
  "water cp",
  "heating curve",
  "design power"
 ],
 "not_reached": [
  "Listed heat_power seams not driven: sysid._begin_bounded:1645, sysid._size_step_power:1959/1992 (step-test sizing, q_max = Pmax*cop with no part-load; the error points the safe way), sysid._valve_drive:304 (inverts the same bare product, so it is self-consistent), coordinator._fold_capacity_envelope:9067 (observed cop * measured power: an observation, not a law), accuracy.heat_ask_kw:919, flow_lift.observe_cop:202, flow_meter.cop_evidence:314-315, optimizer._wood_covered_share:1034, topology.outdoor_cop_miss_sek:1502: enumerator false positives or out-of-law observations, read but not driven",
  "First-order decay exp(-dt/tau) vs Euler stepping (sysid.py:151, slab_seed.py:144, room_source.py): not driven; the sysid plant belongs to D7 step 2, and room_source's decays are one module's own closed forms",
  "Price-slot averaging (price_model.hourly_from_entries vs scenario_offer hourly LTS means): read, not driven (different sources, so no shared rule was established)",
  "Defrost penalty: one owner (defrost.DefrostDerate.factor via ThermalModel._derate_factor); no second implementation found by grep, not driven",
  "optimizer predicted_cost (paid_cost_of, PV- and tariff-aware) vs plan view totals: different scope, not compared",
  "Degree-minutes: no implementation in the package (grep -i 'degree.minute' prints nothing)"
 ]
}
```

### M8-D

```
{
 "enumerator": "ls custom_components/heatpump_optimizer/*.py, scanned by four seam rules: M8-D_config_reads.py --enumerate (45), M8-D_elapsed.py --enumerate (26), M8-D_step_walk.py --enumerate (38), M8-D_stored_instant.py --enumerate (18), plus grep -nE '% window|// window' (2)",
 "universe": 128,
 "examined": 128,
 "not_reached": [
  "config reads enumerated but not driven (33 of 45), e.g. away.py:341/344, grid_fee.py:315, quiet_windows.py:417/419/449/558/560, thermal_model.py:194/1071/1075/1078/1101, topology.py:878/1306, modbus_prefill.py:239, quick_setup.py:143, presets.py:317, scenario_offer.py:270-274: time",
  "elapsed readings enumerated but not driven (17 of 26): disinfection.py:211, notifier.py:238, supply_hold.py:313/318, duty_switch.py:709, debugger.py:817/855, assistant_flow.py:295 (utcnow, likely agrees), curve_learning.py:127 / snapshots.py:97 / debugger.py:479 (stored_instant operands, likely agree), coordinator.py:9672, open_meteo.py:155/232/234, tariff.py:343 (wall by intent), dhw_schedule.py:668-669: time",
  "stamp shifts enumerated but not driven (34 of 38): date arithmetic (wall by intent) and wood_fuel.py:269/280, sysid.py:1567, supply_hold.py:199, dhw_schedule.py:844: time",
  "hold/release expiry boundary (boost, frost_hold, manual_plan, slab_keep, fault_hold, off_restore): boundary comparisons read, no agreement harness: time",
  "price/forecast resampling to the solver grid: coordinator.py:7166 holds the last forecast entry past its end, against plan_step.covering_index's end rule; documented as intentional ('the caller pads flat'), not driven",
  "persisted numeric leaf reads (float(data.get(k, d)) in about 15 from_dict loaders) against store._sanitize/finite_float: not driven: time",
  "shape_copies relation: not measured; the copies above are expression-level inside larger functions, below a whole-function shape window (read, not run)"
 ]
}
```

## Non-findings examined

### M5 (5)
- {"what": "Every train module has a production owner (no dead module)", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M5_docs_owner.py --repo .", "number": "RESULT no_importer=0 modules. 33/33 have at least one production importer, and 10 have exactly one: approach<-draw_range, arbiter_record<-pump_arbiter, circulation/fabric_learning/number_restore/slab_keep<-coordinator, comfort_floor<-optimizer, dhw_approach<-duty_switch, flow_limit<-pump_arbiter, process_plant<-topology. No module ownership map exists in tests/ (layout.json classifies repository paths, seam_map.json covers coordinator methods only)."}
- {"what": "Every train module has a doc (module docstring plus a docs/architecture.md module-tree line)", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M5_docs_owner.py --repo .", "number": "RESULT no_docstring=0, no_docs_mention=0. thin_docstring=1 (scenario_offer: a 13-word one-line docstring; lead for D5). For 26/33 the only docs/ mention is the architecture.md tree comment. Exposure: read docs/."}
- {"what": "Probe arm: one ledger-credited core (function-scope) mutant per module is killed by its behavioural crediting driver", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M5_pin.py --repo . --arm probe --jobs 2", "number": "Run 1: RESULT probe_killed=27 of 27 driven to completion; run 2 (--modules circulation,dhw_approach,learning_freeze,number_restore,room_history,room_record --timeout 3600 --jobs 3) killed 4 more: dhw_approach (features_plan.py), learning_freeze, number_restore and room_history (features.py). So 31 modules are executed-pinned: approach, arbiter_record, assistant, assistant_flow, comfort_floor, cop_law, dhw_charges, dhw_start, duty_ledger, fabric_learning, fault_hold, fault_log, flow_anchor, flow_limit, frost_hold, heat_price, hybrid_source, process_plant, pv_forecast, room_source, rooms, scenario_offer, scenario_savings, settings_index, slab_keep, solve_gate, valve_store"}
- {"what": "29 of the 33 modules have zero ledger-unpinned sites", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M5_pin.py --repo . --list-unpinned", "number": "RESULT ledger_unpinned_sites=155, all in process_plant (1/46), room_source (43/196), scenario_offer (32/128) and scenario_savings (79/174)"}
- {"what": "LEAD, inconclusive: two ledger killed_by entries not reproduced", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M5_pin.py --repo . --arm probe --jobs 3 --timeout 3600 --modules circulation,room_record", "number": "circulation.py:61 command BOOLOP (ledger: killed by tests/features.py, rc 0->1, failed=2) and room_record.py:51 record_of RETURN_DEL (ledger: features.py) both SURVIVED features.py. In the .git-less temp copy, features.py baselines red with 2 failing checks (entities.py with 63), so a kill on those same checks would be masked. Not a finding until re-run in a git worktree with a green baseline. The circulation mutant makes every pump turn-on return early."}

### M6 (6)
- {"what": "No module of the 128 is unreachable from a production entry point (every one is imported on some path from __init__/platforms/config_flow/diagnostics/repairs/process_worker, incl. _async_lazy string imports)", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_reach.py", "number": "RESULT unreachable_modules=0"}
- {"what": "No method or property is production-unreachable under conservative resolution: agrees with structure.py dead_methods=0", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_reach.py --list | grep 'member def' | wc -l", "number": "0"}
- {"what": "No top-level def/class is kept alive only by structure.py's untyped x.n name arm (reachability with _async_lazy/import_module modules resolved and the arm removed loses nothing)", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_reach.py", "number": "RESULT name_kept_top_level=0"}
- {"what": "128 symbols unreachable at runtime are typing-only (Protocols, type aliases, TypedDict/dataclass views loaded only from annotations or TYPE_CHECKING imports); read by mypy, not dead", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_reach.py --list | grep -c '\\[t\\]'", "number": "RESULT typing_only=128 (runtime_unreachable=135 = 128 + 7); spot-check: every non-Protocol, non-TypedDict top-level [t] row is a type alias (Callable[...], tuple[...], TypeVar)"}
- {"what": "No dynamic-lookup candidate among the unreachable: none of the 7 has its name as a string literal in production code, services.yaml, strings.json, icons.json, __all__ or as a _LAZY_ATTRS key; the getattr(const, f\"CONF_{..}\") constants of structure.DYNAMIC_REFERENCES are reached by the harness's f-string-prefix rule", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_reach.py", "number": "RESULT unreachable_c_dynamic_candidates=0"}
- {"what": "70 class members are framework overrides (a non-package base in the runtime MRO defines the name) and are rooted, not dead", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_reach.py", "number": "RESULT override_roots=70, class_import_failures=0"}

### M8-B (5)
- {"what": "temperature DELTA scale: heat_curve._DELTA_PER_K is the exact inverse of inputs.read_temperature_delta_k over 11 units (K, degC spellings, degF spellings, None, '', kW, %)", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-B_parse_agreement.py", "number": "disagreements_delta=0, agree_probes_delta=11/11"}
- {"what": "inputs.number_reading, inputs.state_power_kw, replay_doc.numeric agree with const.finite_float on all 15 text probes (InputReader.read refuses non-finite via _value_in_model_units, inputs.py:956)", "command": "same harness", "number": "only pump_arbiter cells in disagreements_num_text=4"}
- {"what": "entity.payload_number and replay_doc._number agree with finite_float on all non-text finite/non-finite/bool/None probes (text refused by documented design); sole residue: payload_number accepts an int past a double", "command": "same harness", "number": "num_only=2 of 30 cells"}
- {"what": "delegating copies agree by construction: boost._parse_until, away.parse_return_time -> drift.stored_instant; room_source._bounded_float, modbus_prefill._number, price_model._raw_value, entry_config._refused_number -> finite_float; pv_forecast._unit_scale, external_heat.reading_of, inputs.temperature_from_c -> const unit tables; coordinator._comparable_ts -> drift.comparable_ts", "command": "read at baseline; drift.stored_instant/finite_float driven in the harness", "number": "0 private logic"}
- {"what": "no other int(float|round(...)) under a try lacking OverflowError in the package", "command": "AST sweep (same rule as harness seam): python3 - over custom_components/heatpump_optimizer/*.py", "number": "1 hit (pump_arbiter.py:1514)"}

### M8-C (7)
- {"rule": "COP law, scalar ThermalModel._cop_law/compute_cop vs batch twin ThermalModel._batch_cop (nameplate, cop_flow_carnot, flow_curve_cop, performance map, map+carnot, cop_scale 0.8; 8 outdoor x 5 tank temps)", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-C_physics_money_agreement.py", "number": "cop_law_disagreements=0 (bitwise tolerance 0); seams_cop_law=2. compute_cop_dhw and dhw_planner._dhw_cop_profile delegate to _cop_law (read), heat_price.space_cops calls compute_cop"}
- {"rule": "Whole-house loss coefficient: ThermalParameters.house_heat_loss_base*scale vs optimizer._house_ua_kw_per_c, coordinator._space_demand_kw (/dT), coordinator._effective_house_heat_loss, ThermalModel.effective_heat_loss_coefficient at calm, battery.build loss components (single/two zone x 3 scales)", "command": "same", "number": "house_ua_disagreements=0 (1e-3 rel); seams_house_ua=3 (an agreeing duplicate: _space_demand_kw and _house_ua_kw_per_c re-spell house_heat_loss_base)"}
- {"rule": "Carnot lift ratio", "command": "grep -n '273.15' custom_components/heatpump_optimizer/*.py", "number": "1 implementation (cop_law.carnot_ratio), called by flow_lift_factor, _batch_cop, map_cop"}
- {"rule": "Water heat capacity m*cp*dT", "command": "grep -n 'WATER_SPECIFIC_HEAT\\|WATER_CP' custom_components/heatpump_optimizer/*.py", "number": "1 constant (const.WATER_SPECIFIC_HEAT); WATER_CP_KJ_PER_KG_K derived from it; every tank capacity reads it. sensor._gap_probe_terms prices documented defaults (docstring says so), not the model's store"}
- {"rule": "Heating/weather curve", "command": "grep -n 'def curve_supply_temp\\|def flow_target_for_indoor\\|def curve_flow_temp' custom_components/heatpump_optimizer/*.py", "number": "1 chain (flow_target_for_indoor -> flow_lift.curve_supply_temp -> ThermalModel.curve_flow_temp); pump_arbiter._flow_target reads curve_flow_temp"}
- {"rule": "Part-load heat at plan-published COPs (hybrid_source._planned_pump_kwh)", "command": "read heat_price.space_heat_cops", "number": "its cops already carry partload_factor, so cop*P agrees with delivered_heat_kw: not a seam of finding 1"}
- {"rule": "Design power Pmax*cop_nominal_floored (emitter sizing)", "command": "grep -nE 'max_electrical_power \\* p.cop_nominal_floored' custom_components/heatpump_optimizer/*.py", "number": "7 sites, all the same expression on the same floored property: one convention, agreeing"}

### M8-D (7)
- {"what": "elapsed-time copies coordinator._utc_age_seconds, ledger._real_hours, heat_energy._hours and heat_curve._age_s (stored text) agree with drift.utc_elapsed_seconds on DST and null probes", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_elapsed.py --verbose", "number": "0 disagreements each, 10 probes each"}
- {"what": "metering-window phase: tariff._window_slot and optimizer._window_offset_steps agree, DST days included", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_window_phase.py", "number": "RESULT disagreements=0 of 2304 probes"}
- {"what": "replay_doc._pv_time agrees with drift.stored_instant", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_stored_instant.py --verbose", "number": "0 of 11 probes"}
- {"what": "price_surcharge read: pull_prices and scenario_offer agree with EntryConfig on every JSON-storable probe except True (bool)", "command": "PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_config_reads.py --verbose", "number": "1 storable disagreement of 11 (the other 2 are nan/inf, which cannot be stored)"}
- {"what": "config merge {**entry.data, **entry.options}: one literal expression at every site. debugger.py:1011 reads entry.options only, which agrees because entry_config.DATA_ONLY={'name'} and __init__.async_migrate_entry re-places keys via entry_config.placed()", "command": "grep -c over custom_components/heatpump_optimizer/*.py for '{**X.data, **X.options}'", "number": "12 identical sites"}
- {"what": "horizon length: OptimizationConfig.n_steps is the only horizon_hours*60/time_step_minutes", "command": "grep -nE 'horizon_hours\\s*\\*' custom_components/heatpump_optimizer/*.py", "number": "1 site"}
- {"what": "fault_hold.holding (fault_hold.py:94) is in the elapsed enumerator but normalises both stamps with dt_util.as_utc first, so it agrees by construction (read, not driven)", "command": "sed -n 88,94p custom_components/heatpump_optimizer/fault_hold.py", "number": "both operands as_utc"}

## Coverage gaps

- **M5**: done, 33 of 33 modules on all three legs (test pin, doc paragraph, one owner).
  - Mutation runs used a temp copy with no `.git`, so `tests/entities.py` (63 checks) and `tests/features.py` (2 checks) were already failing before any mutation. A kill in those two scripts could be hidden.
  - Unresolved lead, not a finding: the ledger says `features.py` kills circulation.py:61 and room_record.py:51, but both mutants survived here. This needs a re-run in a git worktree whose baseline is green.
  - Possible equivalent mutants (CMP_BOUND): scenario_offer.py:216 and room_source.py:554.
- **M6**: done, 128 modules and 6401 symbols.
  - HA itself was not run; it was stood in for by the hastub stub.
  - `unreachable_total` is a lower bound, because an untyped `x.n` keeps every member named `n` alive.
- **M8**: done in three rule families (B: input parsing, C: physics and money formulas, D: time, slots, persistence and config), all 128 modules scanned. Enumerated but not driven:
  - B: about 120 store `from_dict` numeric loaders, which `tests/finite_boundary.py` already sweeps, plus config float() sites and the state-age family.
  - C: the remaining heat_power seams, listed in M8-C coverage.
  - D: 33 of 45 config reads, 17 of 26 elapsed readings, 34 of 38 stamp shifts, and the hold/release expiry boundaries.
- **Merged**: M8-B's `coordinator._stored_isoformat` finding was folded into M8-D's persisted-instant finding, one finding per mechanism.
- **Lead for D5** (not measured here): scenario_offer's module docstring is thin, 13 words.

DX0 (security and privacy) matters found: 0. None is recorded here.
