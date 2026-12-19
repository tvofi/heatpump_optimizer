STATUS: FINAL
# D8 slice 3 of 3 -- seat D8-s3 (steps M4 enabled-by-default, M5 matrix graduates)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Slice rule: `scopes.json` D8
has `seats` {s1,s2,s3}; index 2 leaves remainder 2 = k-1, so this slice owns s3.

## Items covered (enumerator)
- `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D8-s3` -> 6 cells (M4+M5 x
  sensor.py, binary_sensor.py, climate.py, switch.py, button.py, entity.py). **universe=6 examined=6.**
- Entity population behind those cells (harness/roster.py, real coordinator + real `async_setup_entry`
  of sensor, binary_sensor, button, switch, datetime, climate): **84 entities, 64 enabled by default**,
  in 5 arms (ordinary, power_meter, capacity_tariff, pv, debug) -- every entity examined in every arm.
- Card dependencies: every literal entity id and every `"_suffix"` literal in
  `www/heatpump-optimizer-card.js` that resolves to a built id (incl. runtime-derived `statEntity`
  suffixes such as `_plan_monthly_savings`): **34 entities**.
- README: the "Disabled by default" list (20 names) and the first-hour rows.
- M5: `tests/*.py` (all) scanned for a graduated matrix; the committed round-3 matrix run at baseline
  (25 cells x 84 entities, 2 cycles).

## Findings: 3 (findings.jsonl)
- D8-k3-1 (medium, M4): opt-in measured-power and capacity-tariff sensors stay disabled when their
  feature is configured (2+2 entities alive but off; 0 under a configuration-keyed default).
- D8-k3-2 (low, M4): Learning Finalize Debug Collection button is enabled by default but can only be
  lit by an options-only flag; its waiting_for never reaches HA's state machine (1 -> 0).
- D8-k3-3 (low, M5): no graduated D8 matrix in tests/ (0); the committed round-3 matrix misreads 3 of 8
  first-hour entities as enabled because it reads the static `_attr_` default (3 -> 0).
DX0-territory findings: 0.

## Non-findings (held, with the number)
- README "Disabled by default" list equals the production disabled set: 20 names, set difference
  0 both ways (scratch script over roster.build ordinary arm + strings.json names).
- Card dependencies disabled by default on the ordinary install: 3 (`dhw_temperature`,
  `lower_floor_temperature`, `valve_target_recommendation`), all configuration-gated (off and
  unavailable without their input, on once configured -- ConfiguredInputMixin / DHW gate /
  _MixingValveGate); no card dependency is alive-but-off in any arm (`*_alive_but_disabled` lists
  contain no card id). The headline set (HEADLINE_SUFFIXES, `_plan_monthly_savings`) is all enabled.
- Ordinary arm: `ordinary_alive_but_disabled=0` (only the declared duplicate upper_floor_temperature
  is alive and off).
- PV arm: `pv_alive_but_disabled=0` (Solar Surplus Forecast not lit by the stub forecast; see gaps).

## M4 inventory: on by default that a typical user rarely reads (no finding; judgement for the owner seat)
Enabled, category None (device Controls): Learning Reset Heat Loss, Learning Reset Comfort Weight,
Learning Run System Identification, Learning Measure Power Response, Prediction Accuracy Diagnose
Last Interval, External Heat Block Override. Enabled diagnostics: Optimization Schedule Steps,
Predictive Optimization Insight, Indoor Temperature (Predicted).

## Leads (outside this seat's cells; not findings, no harness)
- D8-s1 (M2) / D4: `sensor.py` MonthlySavingsSensor is unavailable with no savings rows (fresh
  install), so HA drops its `waiting_for`; the card's `healthWaitingWhy` (card ~13941) reads that
  attribute on the stated premise "the sensor stays available while it waits".
- D3: `tests/entities.py:14005` `_ord_shipped_dead` accepts a raw `waiting_for` on an unavailable
  entity, an attribute Home Assistant never writes while unavailable (5 of 5 such entities pass on it).
- D8-s1 (M1/M2): the round-3 matrix at baseline prints frozen_while_input_moved=14,
  available_unknown_all_features=2 (away_return, plan_optimization_score), dead_where_data_exists=1
  (OptimizationScoreSensor); see its stderr lines.
- D10: reset buttons above carry no entity_category.

## Coverage gaps
- PV and wood arms not lit: PVSurplusSensor needs a PV forecast the arm does not inject; the wood pair
  needs a full furnace configuration (README:763 list). Their static-off defaults (same mechanism as
  D8-k3-1, listed in tests/entities.py:14092) are therefore not measured alive here.
- Frequency advisor / contract comparison / heavy-day: evidence-gated, not lit in a two-cycle run.

## Harnesses
- `harness/roster.py` -- M4 (D8-k3-1, D8-k3-2); flags `--perturb-optin`, `--perturb-debug`, `--table`.
- `harness/m5_graduation.py` -- M5 (D8-k3-3); flag `--perturb`; about 3 min.
Run from the baseline root with `PYTHONPATH=tests/hastub`; thread_factor=1.000 on every run;
load1 0.03-1.94 (counts only, contention-immune).
