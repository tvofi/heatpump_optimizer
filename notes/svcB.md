# svcB — D17 slice 3, kind=service, baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Enumerator: `python3 tools/audit/enumerate.py d17-features --kind service` (18 lines); this seat's items: 9
(reset_heat_loss_learners, restore_learned_snapshot, run_optimization, set_away, set_boost, set_mode,
set_thermal_parameters, simulate_plan, suggest_settings).

Harness wiring note (applies to every svcB harness): `tests/harness.py:FakeHass.async_create_task` closes
spawned coroutines, so the coordinator's store restores (away override, boost session, snapshots, ...)
never run under the stock stub. Each harness subclasses it (`RealTaskHass`) so spawned tasks run on one
event loop, and patches `coordinator._run_in_process` to call the solve inline (same code the child
interpreter runs) so a spy on optimizer symbols sees it. An earlier probe without the subclass showed the
away override "lost" on restart; that was the stub, not production (recorded as a harness gap, not a finding).

exposure: read README.md, docs/configuration.md (services section, temperature and away pages),
docs/how-it-works.md (Away and holiday mode), services.yaml, strings.json.

## set_away
Documented effect (strings.json services.set_away; docs/configuration.md "set_away" + "Holiday daytime comfort ...
Away setback still wins if away is active"; Holiday-profile calendar row): turning the override on puts the
plan on the away setback (16 °C default) — on weekdays, weekends (weekend comfort pair) and holiday-calendar
days alike — `active:false` clears the return time, a return time set while off is stored without turning
away on, at least one field is required, and the override is one store that survives a restart.
Oracle: per-step comfort target and floor of the live solve > 16 °C counts 0 with away on, for each day type
and after unload+setup; control (away off) 96/96.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_away_daytype.py` →
weekday/weekend/holiday/weekend-after-restart targets_above_away=0, floor_above_away=0; control 96/96.
`--perturb` (setback without weekend/holiday fields) → weekend 96, holiday 96, restart 96, weekday 0.
Field semantics (probe, same wiring): active+return → store {active:true, return:…, migrated_helpers:true};
after unload+fresh setup override active with same return; run_optimization → away_active True, target 16.0;
active:false → override off, return None; return only → stored, active False; active:true keeps return;
return "" clears; `{}` refused by schema (MultipleInvalid).
Verdict: NON-FINDING (owed cell: weekend and holiday comfort fields under away — covered, 0 of 96 steps).

## set_mode
Documented effect (strings.json services.set_mode.fields.mode; docs/configuration.md "set_mode"): auto = full MPC;
comfort = hold comfort temperature, ignore prices; economy = the plan may take the house up to 1.5 °C below the
comfort floor, never below 15 °C; boost = maximum heating power; off = optimizer disabled, pump left in its default
state.
Oracle: economy floor = auto floor − 1.5 at every step and ≥ 15 °C at every step; comfort action power the same at a
dear and a cheap price; boost power_normalized 1.0; off: no turn_off of the configured heat-pump switch.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_set_mode.py` → economy_floor_drop_min=max=1.50;
off_switch_turn_off=0 (no writes at all); comfort power_normalized 0.7 dear and cheap; boost 1.0 dear and cheap;
turn_off 0 in each. `--perturb` (ECONOMY_MIN_TEMP_WIDENING=0) → drop 0.00/0.00.
The same harness's `economy_low_floor_below_15=36` (min 16) led to `svcB_economy_floor.py`:
economy floor below 15 °C on 36 of 96 steps for min 15.0/15.5/16.0/16.5 (lowest 14.50), 0 at 17.0; controls 0;
`--perturb` (clamp after night offset) → 0 in every cell. Planned room temperatures stayed ≥ 15 in those cells.
Verdict: FINDING D17-k3-svcB-1 (economy floor below 15 °C at night, low); rest of set_mode NON-FINDING.
Not measured: mode persistence across restart (no document promises it for the service).

## set_boost
Documented effect (strings.json services.set_boost + fields; docs/configuration.md "set_boost"; README boost rows):
duration D starts a D-minute boost (a press on a running one restarts it); neither length → 2 h; extend adds to the
running boost keeping its start, or on a stopped channel starts one of that length; never > 8 h from start;
duration+extend refused; active false stops; dhw on a tankless entry refused before anything is written; block on
one channel = its 2 h block; channel all only with block, blocking every channel for the duration; active false
clears a block. A running boost applies maximum heat on its channel.
Oracle: minutes held in boost.held_for(coord) after each call on a frozen clock; refusal raises with state unchanged.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_set_boost.py` → duration60=60; no_length=120;
space_boost_action_power_normalized=1.0 (space_reason boost); extend60 after 30 min → 90 remaining, start kept;
cap_from_start=480; duration on running → 45; duration+extend refused (MultipleInvalid), unchanged; across
unload+setup dhw 45 and space 90 remaining; active_false=0; extend_on_stopped=90; block_space=120, cleared 0;
all without block refused (ServiceValidationError); block all 90 → {dhw 90, space 90}; cleared; tankless dhw refused,
nothing written. `--perturb` (BOOST_MAX 10 h) → cap_from_start=600.
Verdict: NON-FINDING. Not measured: entry_id omitted on two loaded entries (single-entry harness).

## run_optimization
Documented effect (strings.json services.run_optimization; docs/configuration.md "run_optimization"): fetches prices
and weather and re-solves/actuates/publishes now, like Optimize Now; fails with an error when the optimization cannot
run — fewer than four price steps available, or the solve failed — rather than returning as if a plan was computed.
Oracle: last_optimization advances on success; raise + no advance when published price steps < 4 or the solve raises.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_run_optimization.py` → rows48 (known 96), rows3 (11),
rows2 (7): raised False, advanced True; rows1 (known 3): raised False, advanced True, status optimal;
solve_failed: raised True (HomeAssistantError), advanced False. `--perturb` (guard counts published steps) → rows1
raised True, advanced False. With 0 rows the price fetch fails at setup (ConfigEntryNotReady), before the service.
Verdict: FINDING D17-k3-svcB-2 (no-prices error unreachable; low). Re-solve and solve-failed halves NON-FINDING.

## reset_heat_loss_learners
Documented effect (strings.json services.reset_heat_loss_learners + fields; docs/configuration.md): returns the
learned house heat loss scale and lower floor loss ratio (or only the named one) to 1.0, learners start collecting
again, comfort weight / hot water / COP / defrost learners untouched, plan recalculated straight away.
Oracle: published scale/ratio 1.0 and samples 0 after the call and after unload+setup; unnamed learner kept;
last_optimization advances within the call.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_reset_heat_loss.py` (seeded 1.30/0.80, 25 samples,
persisted and re-loaded) → both: scale 1.0, ratio 1.0, samples 0,0; others unchanged (True; note they sit at their
defaults, so this half is weak); replanned True; after restart 1.0/1.0; house only → scale 1.0, ratio 0.8 kept
(0.8 after restart). `--perturb` (save no-op in the call) → after_restart_scale=1.3 ratio=0.8.
Verdict: NON-FINDING.

## restore_learned_snapshot
Documented effect (strings.json services.restore_learned_snapshot + fields; docs/configuration.md): rolls every
learner back to the newest weekly snapshot captured with healthy inputs and in-band accuracy; fails with an error when
none qualifies; source refit accepts the drift advisor's refit only while the alarm is raised with three settled days;
until the next weekly snapshot after a factory reset it undoes that reset (settings and learned values come back).
Oracle: published house_heat_loss_scale back to the snapshot's value (and after unload+setup); raise when no/only
unhealthy snapshot, and for refit without alarm; after factory_reset(both) the dropped setting and the learned scale
return.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_restore_snapshot.py` → no_snapshot raised
(HomeAssistantError); refit_without_alarm raised; unhealthy_only raised; healthy in-band snapshot: drifted 1.60 →
restored 1.30, 1.30 after restart; factory reset undone: min_temperature 17.5 back, scale 1.30 (and after restart).
`--perturb` (_apply_learner_payloads no-op) → restored_scale 1.6 (the factory-undo path rewrites stores, unaffected).
Harness gaps found on the way (not findings): the stub's config_entries.async_unload/async_setup are no-ops, so the
factory reset/undo needed them routed to the real unload/setup; a snapshot whose accuracy summary has no bias does not
qualify (by design, best_restore).
Not reached: the refit acceptance path with a raised alarm and three settled days (needs days of drift evidence).
Verdict: NON-FINDING.

## set_thermal_parameters
Documented effect (strings.json services.set_thermal_parameters + 31 fields; docs/configuration.md): writes model
parameters at runtime; omitted fields left alone; entry_id names one entry, omitted = every loaded entry; unparseable
dhw_windows refused; two-zone refuses house_heat_loss_coefficient; on a tankless entry dhw_windows/dhw_tank_volume
"validated but not stored, so the call never switches hot water on"; physics ranges wider than the UI.
Oracle: running model value + stored option after the call and after unload+setup; unnamed option unchanged; other
entry untouched; refusals raise; tankless call applies its other fields without storing the presence keys.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_set_thermal.py` → applied mass 150.0 (above the UI's 80,
within physics 200) and dhw_setpoint 52.0, stored, 150.0 after restart; other entry 10.0 / {}; unnamed min 18.5;
unparseable windows raised, nothing stored; two-zone house field raised; tankless {mass 12.5, tank 200} raised,
mass 10.0, nothing stored; mixed install (entry_id omitted) raised for both. `--perturb` (documented strip) →
mass 12.5 applied/stored, tank not stored; `--perturb-apply` (update no-op) → applied 10.0, stored None.
Verdict: FINDING D17-k3-svcB-3 (tankless call refused whole, docs say presence keys validated-not-stored; low,
hygiene-leaning: the refusal is the only guard, the doc sentence is the stale half). Rest NON-FINDING.

## simulate_plan
Documented effect (strings.json services.simulate_plan + fields; docs/configuration.md): prices a hypothetical
comfort choice against the current forecast without disturbing operation and returns the cost difference against the
live plan; rate-limited; fails with an error when it cannot run; wood_slots only in the shadow solve, never written.
Oracle: response cost delta > 0 for a warmer target and < 0 for a cooler one; live plan (schedule, last_optimization,
current_action), live opt config and entry data/options byte-identical after three what-ifs incl. wood_slots.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_simulate_plan.py` → warm cost_delta=3.63, cool
cost_delta=-6.23; live_plan_unchanged True; entry_unchanged True; opt_config_unchanged True; wood what-if ran (no error).
`--perturb` (what-if adopted into live config) → live_plan_unchanged False, opt_config_unchanged False (21.0 -> 18.0).
Not reached: the "no plan yet" refusal (setup already solves once in this wiring, so a pre-plan state was not
constructed) and the rate-limit repeat-answer clause (not timed).
Verdict: NON-FINDING.
Lead (D5, strings.json services.simulate_plan.fields.wood_slots): the description says each object carries "a start,
an end and a volume in liters" but the parser (wood_fuel._wood_slots_error) requires the key `liters`; a slot with
`volume` is refused as invalid_wood_slots. The key name appears nowhere in services.yaml/strings.json.

## suggest_settings
Documented effect (strings.json services.suggest_settings + fields; docs/configuration.md suggest_settings): parses and
validates an hpo-suggest/1 reply against the entry's suggestible catalog and plant-shape guard without writing options
or store files; exactly one of answer / ai_task_entity; stage=true holds accepted changes in memory for 5 minutes for
one single-use review on opening Configure.
Oracle: entry data/options and every store document byte-identical after the call; staged slot popped by the options
flow (assistant_flow._pop_staged_proposal) at 4 min, not a second time, not at 6 min; both/neither sources raise.
Ran: `PYTHONPATH=tests/hastub python3 $S/out/harnesses/svcB_suggest_settings.py` → accepted 2, refused 1
(target_temperature not-suggestible), options_unchanged True, stores_unchanged True, staged without stage False;
staged True; staged_at_4min True; second_pop False; staged_at_6min False; both sources raised; neither raised.
`--perturb` (TTL 600 s) → staged_at_6min True.
Not reached: the ai_task_entity path (no AI Task entity implementation in the stub).
Verdict: NON-FINDING.

## Coverage
enumerator `python3 tools/audit/enumerate.py d17-features --kind service`, universe 18 lines, this seat's slice 9;
examined 9, not_reached 0 items (sub-clauses not reached, by item: simulate_plan pre-plan refusal and rate limit;
restore_learned_snapshot refit acceptance with a raised alarm; suggest_settings ai_task_entity path; set_boost
entry_id omitted across two entries; set_away hot-water minimum under holiday hot-water windows).
Findings 3 (D17-k3-svcB-1 set_mode economy floor, -2 run_optimization no-prices error unreachable,
-3 set_thermal_parameters tankless refusal vs docs). Non-findings: set_away (owed cell), set_boost,
reset_heat_loss_learners, restore_learned_snapshot, simulate_plan, suggest_settings, and the remaining clauses of
set_mode / run_optimization / set_thermal_parameters.

## Leads (not findings, no harness)
- D17 option seat, docs/configuration.md "Coldest acceptable temperature" ("The coldest the plan will take the
  house"), optimizer.py OptimizationConfig.get_temp_bounds: the night floor is min_temp − 0.5 in auto mode too
  (svcB_economy_floor.py control_auto_min16 lowest_floor=15.50 with min 16.0). Check the option's effect sentence.
- D5, strings.json services.simulate_plan.fields.wood_slots / wood_fuel._wood_slots_error: required key `liters`
  is not named in the description or services.yaml (a `volume` slot is refused invalid_wood_slots).
- D3, tests/harness.py FakeHass.async_create_task (closes every spawned coroutine) and FakeConfigEntries
  async_unload/async_setup (record-only): store restores (away override, boost session, snapshots) never run under
  the stock stub, and factory_reset / restore-undo never actually unload and set up — a restart-persistence test
  built on them pins nothing about the restore.
- D16/D6, set_thermal_parameters write path: with the refusal removed, dhw_tank_volume is stored on a tankless entry
  (stored_tank=200 under a bare no-op perturbation) — the refusal in services._refuse_presence_without_tank is the
  only guard; any fix for D17-k3-svcB-3 must keep the key unstored.
