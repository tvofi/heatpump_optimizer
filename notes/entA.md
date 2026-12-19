# entA — D17 slice 3, kind=entity, baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Enumerator: `python3 tools/audit/enumerate.py d17-features --kind entity` (18 lines); entA's items: 9.
Rig: `scratchpad/entA/rig.py` — FakeHass + FakeEntry through `tests/harness.py:ha_setup_entry(integration, ...)`
(real `HeatPumpOptimizerCoordinator`, offline entity price feed seeded as in `tests/entities.py:_seed_prices`),
entities from each platform's own `async_setup_entry` (the `tests/entities.py:collect` path), driven through
their own methods. Exposure: README.md, docs/configuration.md, docs/how-it-works.md, strings.json read as oracle.

## button.optimize_now
- Documented effect: "Force an optimization run. Unavailable while one is in flight" (README.md:769, Buttons table);
  "does the same thing [as run_optimization]... A run that cannot happen fails with an error — too few price
  steps available, or the solve itself failed" (docs/configuration.md:1816-1818).
- Oracle: press -> exactly one solve (`coordinator._await_optimize` called) and `_last_optimization` moves, in every
  mode; with < 4 price steps -> HomeAssistantError(run_optimization_no_prices) and no solve; `available` False inside the solve.
- Ran: `scratchpad/entA/t2.py`, `t3.py`, `t4.py` (PYTHONPATH=tests/hastub, from worktree root).
- Result: modes auto/economy/comfort/boost/off: solves=1, err=None, last_optimization moved (5/5). Two quarter-hour
  price steps: solves=0, HomeAssistantError run_optimization_no_prices, in auto/comfort/off (3/3). available
  during solve = False, before/after True (auto, comfort).
- Verdict: non-finding.

## button.learning_run_system_identification
- Documented effect: "Arm the commissioning step test for the next mild, cheap night. Refuses a press with an error
  until *Allow a one-off measurement experiment* is enabled" (README.md:770); "will not repeat on a house that has
  already converged"; "while the fit waits for its 30-day gap" (docs/how-it-works.md:1275-1282); the result says which
  experiment was armed and why (how-it-works.md:1300-1304).
- Oracle: option off -> ServiceValidationError, nothing armed; option on -> phase armed, published in
  data["system_identification"]; the arm holds until the night (survives a restart); after a fit the 30-day gap refuses a press.
- Ran: `scratchpad/entA/t5.py`, `t6.py`, harness `out/harnesses/entA_sysid_restart.py`.
- Result: off -> `system_identification_disabled`, active False (both buttons). On -> active True, phase armed, kind fit;
  button unavailable while armed. Restart: armed lost; fit gap lost.
- Verdict: **D17-k3-entA-1** (medium): baseline armed_after_restart=0, fit_gap_kept_after_restart=0; --perturb 1/1;
  null (refresh, no restart) armed=1.

## button.learning_measure_power_response
- Documented effect: "Arm the power-response sweep for the next mild, cheap night ... Needs Pump duty control set to
  Control, a flow or return set-point and a power meter, and the same option as the step test. It changes no setting;
  the result is in Download diagnostics" (README.md:771; docs/how-it-works.md:1307-1320).
- Oracle: minimal install (option on, no flow set-point/meter) -> refused; full install -> armed kind power_sweep with its
  cost bound in the published result; entry data/options unchanged by the press; arm survives restart.
- Ran: `scratchpad/entA/t6.py`, harness `entA_sysid_restart.py`.
- Result: minimal -> ServiceValidationError `system_identification_not_armed_sweep_no_flow`; full -> phase armed,
  kind power_sweep, reason "armed the power-response sweep: up to 12.5 kWh (5 levels of 30 minutes...)"; config
  unchanged True. Restart: sweep_armed_after_restart=0 (same mechanism as D17-k3-entA-1, folded there).
- Verdict: folded into **D17-k3-entA-1**; the arm/refusal/no-setting part is a non-finding (t6.py numbers above).
  Not reached: the sweep's run itself (levels held, draw recorded) needs a simulated mild cheap night with metering; not driven.

## button.learning_reset_comfort_weight
- Documented effect: "Undo the revealed-preference tuning" (README.md:772); the comfort-weight learner "has a reset
  button" (docs/configuration.md:1563; how-it-works.md:1409).
- Oracle: after overrides moved the learned weight off the configured 5.0, press -> learned == configured, evidence and
  overrides 0, the solve config's comfort_weight == configured, published data["comfort_learning"]["learned"] == configured,
  and the same after a restart.
- Ran: `scratchpad/entA/t9.py` (RunHass: setup's store loads run).
- Result: before 9.241 (4 overrides, opt comfort_weight 9.241, published 9.24); after press 5.0 / 0 / 5.0 / published 5.0;
  after unload+setup 5.0 / 0 / 5.0.
- Verdict: non-finding. (Getting a learned weight to reset at all via the thermostat is blocked by D17-k3-entA-2; t9 records
  overrides without the options reload.)

## climate.heat_pump_optimizer
- Documented effect: "a virtual thermostat with HVAC modes (off, heat, auto) and presets (auto, comfort, economy, boost).
  Its target temperature is *your* comfort target, not the per-step setpoint ... and setting it records a comfort-weight
  observation" (README.md:834-837); "Target indoor temperature ... The temperature the thermostat entity shows and sets;
  it must lie between the coldest and warmest acceptable temperatures" (docs/configuration.md:454); comfort learning
  "Every temperature override ... adjusts the comfort weight" (configuration.md:1563).
- Oracle: each preset/hvac mode sets the coordinator mode (heat -> comfort), survives restart; turn_on -> auto, turn_off -> off;
  target shown == target set (not optimizer_setpoint), survives restart, out-of-band refused; with learning on, N overrides
  -> N observations on the live learner.
- Ran: `scratchpad/entA/t10.py`, `t7.py`, `t8.py`, harness `out/harnesses/entA_comfort_override_lost.py`.
- Result: presets economy/comfort/boost/auto -> mode and preset as set, unchanged after restart (4/4); hvac off/heat/auto ->
  off/comfort/auto, unchanged after restart (3/3); turn_off off, turn_on auto; target 22.0 shown while optimizer_setpoint
  19.0, 22.0 after restart; max+0.5 -> ServiceValidationError. Overrides: 0 of 8 counted on the live learner.
- Verdict: **D17-k3-entA-2** (high): baseline overrides_counted=0; --perturb 8; nulls learning-off 0/0, no-reload 8/8.
  Modes, presets, target: non-finding (numbers above).

## button.learning_reset_heat_loss
- Documented effect: "Return the learned house heat loss scale and lower floor loss ratio to 1.0, so the plan uses the heat
  loss values in the settings; learning starts again from there. The other learners are left alone" (README.md:773);
  "the plan is recalculated straight away ... The Learning Reset Heat Loss button resets both" (docs/configuration.md:1957-1963).
- Oracle: from scale 1.3 (50 samples), ratio 0.8 (40), COP scale 0.9 (30) set through `_apply_learner_payloads` and saved:
  press -> scale 1.0/0 samples, ratio 1.0/0, COP 0.9/30 untouched, one solve after the press, all of it after restart.
- Ran: `scratchpad/entA/t11.py` (counts `coordinator._await_optimize`).
- Result: after press scale 1.0 ss 0, ratio 1.0 rs 0, cop 0.9 cs 30, solves=1, last_optimization moved; after restart identical.
- Verdict: non-finding.

## button.learning_finalize_debug
- Documented effect: "End the week of debug data now, so Download diagnostics carries it final. Unavailable unless *Collect a
  week of debug data* is on and the collection has not already stopped" (README.md:774); five self-tests then run once in
  the background (docs/configuration.md:1976-1985).
- Oracle: option off -> unavailable; on -> available; press -> collector final, no more rows, bundle manifest final, five
  self-tests recorded, button unavailable with waiting_for; final survives restart.
- Ran: `scratchpad/entA/t12.py`.
- Result: off -> available False, waiting_for debug_collect; on -> available True, 4 rows; press -> final True, available False,
  waiting_for debug_collect_start, self_tests [stores, accuracy, solver, sensors, feeds], rows added after final 0, bundle
  final True; after restart final True, available False, self-tests kept, rows 4.
- Verdict: non-finding.

## button.diagnose_last_interval
- Documented effect: "Explain the last interval's temperature error input by input, on the Prediction Accuracy sensor"
  (README.md:775; docs/how-it-works.md:1489; configuration.md `diagnose_interval`).
- Oracle: before any settled interval -> nothing published, no error; after settled intervals with a changed realised
  input -> sensor.heat_pump_optimizer_prediction_accuracy carries last_diagnosis with a contribution for that input and
  predicted + sum(contributions) + unexplained == actual.
- Ran: `scratchpad/entA/t13.py` (frozen clock advanced 4 x 15 min, outdoor -3 -> -27 °C).
- Result: first press last_diagnosis None; after 4 intervals {"predicted": 20.99, "actual": 21.0, "residual": 0.01,
  "contributions": {"outdoor_temp": -0.023}, "unexplained": 0.033} on the Prediction Accuracy sensor (sums to actual).
- Verdict: non-finding.

## datetime.away_return
- Documented effect: "When you expect to be back; the recovery heat is bought before it" (README.md:783, 794-797);
  set_away: "Setting a time while the override is off stores it without turning away on ... Turning it off also clears the
  return time ... The Away switch and the Away Expected Return datetime call this service" (docs/configuration.md:1819-1826).
- Oracle: set while off -> stored, away stays off, survives restart; away on with a return 8 h ahead in a cold house (16.5 °C)
  -> more heat in the 4 h before the return and a warmer room at it than with no return; turning away off clears it.
- Ran: `scratchpad/entA/t14.py`.
- Result: set while off -> native 00:00, active False; after restart same. Away on + return: room at return 18.50 °C,
  14.73 kWh in the 4 h before; no return: 15.93 °C, 3.32 kWh; re-set through the entity: 18.50 / 14.75; after restart with
  away on: kept, 18.50 / 14.75; away switch off -> native None.
- Verdict: non-finding. (Weekend/holiday/presence arms not driven for this entity: its documented effect names none.)

## Counts
examined 9 / 9; findings 2 (D17-k3-entA-1 covers two items, D17-k3-entA-2 one); items non-finding 6; not reached 0
(part not reached: the power-response sweep's run itself and the step test's run, which need a simulated night with metering).

## Harness gap noted (non-finding cause)
`tests/harness.py:FakeHass.async_create_task` closes every coroutine, so the coordinator's setup store loads
(`coordinator.py:3678-3692`, `_spawn`) never run under it; a restart rig built on FakeHass reads every learner as
empty and would call any persisted state "lost on restart". The harnesses here subclass it (RunHass) to run tasks.
This is a lead for D3/D11 (instrument), not a production finding.

## Leads (not findings, no harness)
- D6 (README.md:835 vs docs/configuration.md:454): README calls the climate target "*your* comfort target"; configuration.md
  says the plan aims at the daytime/night-time comfort temperatures and the target is what the thermostat shows and sets.
  Measured: target 22.0 left opt_config.comfort_temp_day 21.0 (t10.py). Owner D6, symbol coordinator.target_temperature.
- D1 (climate.py:313-333): every thermostat target change reloads the whole entry (8 reloads for 8 set_temperature calls,
  entA_comfort_override_lost.py); any other in-memory, not-yet-saved state on the coordinator at that moment is lost the
  same way (sysid arm, D17-k3-entA-1, among them). Owner D1, symbol coordinator.async_set_target_temperature.
