# Architect note, round 3: R12-SEAM-actuation-feedback

Issues 4402, 4403, 4404, 4405, 4654, 4728, roll-up 4747. Size L. Read at: origin/main `352b31b694` (#4811 merged; it changes none of the files below); #4859 `f81b7b73a2`; #4854 `28028f372e`; #4843 `8f4b36f271`.
Beside this note, on this ref only: m4_effect (the finder's, unchanged), the arms harness (unchanged) and the drop harness (round 3's cells, commands in their headers) and the spike patch (the whole shape on `352b31b694`; a proof, never merged). Names without code marks are new. Figures marked *spike* ran that patch; the others are in-memory patches of main.

**Round 3 answers the one revise point (`class-open`): a plan is never evidence of itself.** The opening rule reads no planned or commanded value as evidence of a charge; section 3 has the rule, the cells and every other reader. The reviewer's hole is closed, and the sweep found two more that round 2 had: on a *settled* class a combined mode took the planned hot water as the charge, and with no tank probe the "tank" was the plan's own trajectory. Sections 1 and 2 are unchanged: all 33 arm rows print the same on the round-2 and the round-3 spike. Round 1's points 2 to 5 stand as answered.

## Owner
`custom_components/heatpump_optimizer/pump_arbiter.py` owns what a pass writes and books, and calls `duty_legs.py`, `dhw_start.py`, `duty_switch.py` and `freq_control.py`, each keeping its one rule.

## 1. The loop
**Controlled temperature** `cv`: on Flow `heat_pump_supply_temp_entity`; on Return `heat_pump_return_temp_entity`, and no other rung. Not read: no loop, the open-loop target.

**Law**, for a running pump: `target = cv + 2.0 K/kW * error + trim`, `error = booked - drawn`, on the latest meter reading. The trim integrates the error at 0.1 K per kW-minute within +/-1.5 K. Four guards, each measured:
- it learns nothing in a run's first 5 minutes (the start programme), nor while `cv` is at or under the lowest heating write (no authority, so it would wind up);
- it lives on the arbiter state, not the run: an offset belongs to the sensors. Memory only, so a restart starts at zero;
- its negative part lowers the down bound with it. Without that a sensor reading 1 K high can never be followed;
- the down bound, `cv - 0.3 K`, rises by `cv`'s rise since the last pass, because a falling draw raises a return.

Up to the open-loop target; ceiling, limits, cuts and the gate as today. **Stop memory**: `cv` at the last running pass less the target sent. **Before the start**: the modulation floor's target, then the open-loop one after 5 minutes without a draw. **Meter unread** (added after the approval, while building): unknown, not a stop, so the last state read stands for at most 3 minutes, and after that, or before a first reading, no run is known and the open-loop target is written; a read 0 is a stop.

**Why both halves of point 3.** Booked 2.5 kW, 12 cells per arm, "out" is a mean more than 0.25 kW off:

| arm | today | round-1 law | round-2 law (*spike*) |
|---|---|---|---|
| Flow, sensor -1 K | 2.32-2.42, out 0, up to 11 starts | 1.93-1.96, out 12 | 2.42-2.46, out 0, 1 start |
| Flow, sensor +1 K | 2.32-2.42, out 0, up to 11 starts | **3.51-4.00, out 12** | 2.37-2.77, out 1, 6 cells with 2 starts |
| Return, sensor -1 K | 3.24-3.60, out 12 | 1.94-3.25, out 12 | 2.41-3.25, out 1 |
| Return, sensor +1 K | 4.00, out 12 | **3.60-4.00, out 12** | 2.40-3.55, out 1, 6 cells with 2 starts |
| Return, `cv` = buffer rung | 4.00 | 4.00, out 12 | 4.00, out 12 (in-memory) |
| Return, `cv` = floor return 3 K low | 3.42-3.60, 3 starts | 1.25-3.76, out 10 | 1.07-3.76, out 10 (in-memory) |

+1 K costs the round-1 law up to 1.5 kW, not the 0.5 derived in the verdict: the down bound then sits above the controller's own temperature and the pump runs to its top. The other rungs are not offsets of `cv` (the buffer moves apart from it with the draw), so no trim saves them.

`decision: owner` (open, default kept) No loop where `cv` is not read. Flow then draws 3.02-3.54 kW against 2.5 booked with 4 of 12 cells over one start, exactly the option switched off; today it is 2.32-2.42 with 10. **4747 stays open for those installations**; the pull request closes it for the others only.
The inactive loop is visible. The `space_setpoint_power_feedback` text says it needs the supply sensor on Flow and the pump's return sensor on Return; the `heat_pump_supply_temp_entity` text says the loop needs it on Flow; the arbiter's diagnostics gain feedback-off: indoor-setpoint, option-off, no-power-meter, controlled-temperature-unread, or none.

## 2. The other arms (*spike*, 12 cells each)

| arm | mean kW | out | cells over 1 start (today) |
|---|---|---|---|
| Flow / Return warm / Return cold, ideal sensors | 2.48-2.54 / 2.37-3.26 / 2.41-3.42 | 0 / 1 / 1 | 0 (10) / 2 (2) / 6 (1) |
| start programme 3 min at 1.5 kW, same order | 2.49-2.53 / 2.37-2.97 / 2.42-3.50 | 0 / 1 / 2 | 0 (10) / 2 (2) / 6 (1) |
| start programme 3 min at 3.0 kW, same order | 2.42-3.11 / 2.44-3.75 / 2.51-3.72 | 3 / 4 / 6 | 6 (10) / 6 (2) / 6 (1) |
| Flow, supply moving 3.5 K/kW, 1.2 K/kW | 2.26-2.41, 2.36-2.55 | 0, 0 | 1 (9), 1 (10) |
| Flow, supply sensor 1 min late; meter noise 0.15 kW | 2.49-2.55, 2.34-2.53 | 0, 0 | 0 (10), 1 (10) |
| Return warm, 3.5 K/kW; meter noise 0.15 kW | 2.61-3.37, 2.35-2.72 | 5, 0 | 6 (2), 4 (2) |

`FEEDBACK_DOWN_K` therefore holds on supply. A programme above the booked level is the weak spot: no write moves the pump then, and the overshoot stops cells with a 0.5 K stop margin once. Against today: on Return every arm with the return read is out in fewer cells, and several take a second start more often; on Flow every arm starts less, and two are out more (sensor +1 K, 1 against 0; the 3.0 kW programme, 3 against 0).

**Two planned runs, 1 h apart** (extra = starts beyond one per run):

| arm | cells over 1 start, run 1 / run 2 | most extra over both | cells over 1 extra (today) |
|---|---|---|---|
| **known limit**: Return, inlet starts under the gate | 6 / 0 | 1: **accepted** | 0 (1) |
| the same 4 h apart; with the 3.0 kW programme | 6 / 0; 6 / 0 | 1; 1 | 0 (1); 0 (1) |
| Flow; Flow -1 K; Flow +1 K | 0 / 1; 0 / 0; 6 / 0 | 1; 0; 1 | 0 (10); 0 (10); 0 (10) |
| Return, warm start | 2 / 5 | 2 | 1 (1) |
| Return warm, -1 K; +1 K | 2 / 5; 6 / 2 | 2; 2 | 2 (8); 2 (0) |

The stop memory prevents the known limit's second stop, at a price in power: run 2 is out in 5 of 12 cells, up to 4.00 kW (today 12). Dropping the memory gives 0 out and up to 3 extra starts in 6 cells, so it stays.
`decision: owner` The warm Return arm repeats: in 1 of 12 cells (slow controller, 0.5 K margin, 0.5 K entity step) 2 starts in run 1 and 2 in run 2. Default: accept, since today has 1 such cell and is out in 12 of 12 against 1 and 2.

## 3. A hot-water run the pump cannot start
Dropped, never forced. **Opening rule**, judged at each step's first read and latched on `duty_switch._Record`: a run is open if it was open the step before, or the tank is read below its start temperature, or either is unread, or a charge is read to be under way.

**What counts as evidence of a charge**, first answer wins, noted on every Control pass:
1. the pump's own report: the actual-duty role, then the hot-water climate (`read_dhw_running`);
2. the settled or pending running class with the mode select. Pump switched off, class stopped, or a mode without hot water: no charge. Class running and the mode hot water only, on a select whose state is the device's reading (`reads_back`): a charge;
3. the tank. The pump starts a charge below its start temperature and runs it to the set-point, so a charge is under way from a probe reading below start until the set-point, a fall of 1 K under the highest reading since, or a "no" from 1 or 2.

**Class unsettled for good (no power meter, no frequency sensor):** 1 and 3 decide, and 2 only says no. **Without any evidence the run is closed** and its step serves space. The cost is one cut charge after a restart in mid-charge with the tank above start: 0.03 kWh against 0.37 in the cell below, until the tank falls below start. A combined mode pays it on a settled class too, since a running compressor there may be heating. "Unread" means the probe: `state.dhw_temperature` is no reading, because `tank_levels` fills it from the plan's trajectory, or leaves the 55 °C default, when no probe reads.

**One place**: _effective(coord, inp, now) returns the pass's inputs on a plan copy whose hot water is zero to the end of a run not open. `_arbitrate` (Control only) and `_lead_mode` take it before `_step_duty`, so the lease advances once, on what is served, and a dropped stretch cannot run it out. The ledger is handed the booked duty, computed without the lease, so `not-startable` stays its verdict. A boost, a disinfection step, an experiment, a stale plan and a non-plan mode keep the inputs unchanged. A pass outside Control forgets the run and the charge.
**`step_supply` stays on the booked plan**: the switch goes on for a dropped step. It is also the only command on installations with pump duty Off, where the pump's own thermostat judges the tank. Under Control it costs standby draw: 0 kWh and 0 starts measured.
**The solve**, under Control with no observed duty, takes the arbiter's evidence, or an open run on a compressor not stopped, as its charge flag; and a closed run's hot water leaves the draw its start count reads. This replaces round 2's clause, which needed an unsettled class. Outside Control it is as today.

Set-point 48, start below 43, all *spike*, hot-water / space kWh. "Settled" follows the pump's compressor each minute; round 2's table had measured the unsettled fallback only.

| tank 45, both x4, 1.5 kWh of space booked; as the run opens | main, either class | round 2: unsettled / settled | **now: unsettled / settled** |
|---|---|---|---|
| mode Heating | 0 / 0 | 0 / 2.33; 0 / 2.33 | 0 / 2.33; 0 / 2.33 |
| mode DHW, left over | 0 / 0, hot-water mode written | **0 / 0**; 0 / 2.33 | **0 / 2.33**; 0 / 2.33 |
| mode Heating + DHW, left over | 0 / 0, the same | **0 / 0**; 0 / 2.33 | **0 / 2.33**; 0 / 2.33 |
| select without Heating, space running in Heating + DHW | 0 / 0.50 | **0 / 0.52; 0 / 0.52** | **0 / 2.82; 0 / 2.82** |
| a charge ran 42 to 48, cooled to 45, mode DHW left | 0.57 / 0.18 | **0.57 / 0.25**; 0.57 / 2.56 | **0.57 / 2.56**; 0.57 / 2.56 |
| a charge cut at 45 by a heating leg | 0.50 / 0.51 | 0.50 / 2.87, both | 0.50 / 2.87, both |

| other cells | main, either class | round 2: unsettled / settled | **now: unsettled / settled** |
|---|---|---|---|
| **charge under way, tank 45 as a both step opens**, mode either | 0.77 / 0, tank 48 | the same | **0.77 / 0, tank 48; the same** |
| restart in mid-charge at 44, mode DHW | 0.37 / 0.15 | 0.37 / 0.29, both | **0.03 / 0.52**; 0.37 / 0.29 |
| the same, mode Heating + DHW | 0.37 / 0.15 | 0.37 / 0.29, both | **0.03 / 0.52, both** |
| no tank probe, tank 36, hot water x4 | 1.10 / 0 | **0 / 0, both: never charged** | **1.10 / 0, both** |
| switch off, tank 45, both x1 | 0 / 0, hot-water mode, then on | 0 / 0.52, Heating, then on | the same as round 2 |
| null: tank 36, x4; the same from off, x1 | 1.10; 0.97 | equal | equal |

**Null control:** round 2's eight cells, on each class setting, print the same on both spikes, as does every settled cell above but the three marked. **Mutants**, each moving the cell it should: no upper end on the tank rule (cooled), no tank rule (under way), no class-running answer (restart, DHW, settled), a tank not read from the probe (no probe, nulls), no "no" from class or mode (cut at 45).

**The class, every site** (`grep -nE "planned_draw_runs|_newest_running|running_now|charge_under_way|action.get|dhw_temperature|rec.leg|solved_" ` over section 6's files, `freq_control.py` and `duty_ledger.py`):

| planned or commanded value read as fact | disposition |
|---|---|
| run_open's running class; the planned hot water in a combined mode; `state.dhw_temperature` as the tank | **fixed**, above |
| _newest_running (round 2's; readers: run_open and `solve_fields`) | **removed**; `solve_fields` keeps main's expression, read as the flag only outside Control, where nothing is written on it |
| `running_now`, so `solved_running` and the start count | planned draw kept, less a closed run's hot water: prices one start, opens nothing |
| `solved_fields` (what-if) | copies the two readings above |
| `startable_steps`, `drop_unstartable` | take the solve's flag: follow it |
| `_observe_frequency`'s watchdog: "the plan asks for the compressor" | **fixed**: served power, so a dropped run no longer counts as asked |
| the mode select, which may echo our own write | a "yes" needs `reads_back`; a "no" does not, since a wrong one costs a cut charge and never opens a run |
| `_dhw_start_below_c` on the commanded set-point | right as it is: the pump meets that command as the run opens |
| `_current_leg`, `_fields` (the written leg as the pump's) | unchanged: minimum legs space our own switches; a dropped run writes no hot-water leg |
| `_feedback`, `_note_served`, `_approach_write` | running and drawn come from the meter or the class; booked is the target only |
| `recommend`, `evidence_exhausted`, leg level, served power | targets, no question about the pump |
| `_below_plan`'s room, the plan's own when unread | unchanged: it then never reads below plan, so the lease runs its length |
| `_observe`'s ledger tank, `_sweep_tank_cold`, `_dhw_gate_c`: `state.dhw_temperature` with no probe | unchanged, no finding names them. Carry: R12-SEAM-actuation-feedback (item dr-11) |

## 4. Level and frequency
Booked is the leg's level (`duty_legs.py`): space plus hot water on a step with two legs, else space; as round 1. `FrequencyMap.recommend` interpolates (`prework/r12/4405`); 4728 is a missing test.

`_commanded_split` has 14 callers in `coordinator.py` and does not change:
- **Elapsed interval**, before the solve re-cuts the action: `_interval_measured_heat_kw`, `_propagated_slab`, `_replay_gate`, `_async_learn_heat_span`, `_interval_space_power`, `_cop_reference_curve`, `_fold_measured_cop`, `_async_learn_house_heat_loss`, `_async_learn_lower_floor_loss`, `_update_current_state`. The latch is about the current step, so applying it here would pair two different steps.
- **What was booked**: `_record_accuracy` (two calls), `_run_system_identification`.
- **`_commanded_power`**, also read by the external-heat, immersion, capacity and peak readers: unchanged.

Only `_command_frequency`, `_freq_view` and the watchdog in `_observe_frequency` call the new served-power function (coord, split; in the spike patch), which reads _effective. Measured on 1.5 + 2.0 kW: run not served 1.5; boost, disinfection, experiment, duty Off after a dropped pass under Control, and tank below start each 3.5. Duty Off is tested in served power, so a latch left from Control is not read. Whichever reader comes first judges the step; the others read the latch.

## 5. Setups (`tools/audit/enumerate.py d12-cells`)
| row | behaviour |
|---|---|
| indoor unit; no power meter; option off | no loop, as today; level and drop apply, the drop on section 3's evidence 1 and 3 |
| Flow, supply read / not read | law / open loop, feedback-off says why |
| Return, pump return read / only buffer or floor return | law / open loop, feedback-off says why |
| buffer, mixing valve, two zones, extra heat | never `cv` |
| power switch | section 3 |
| no hot water; tank probe or hysteresis unread | never dropped |
| diverter; combi tank | same latch; a combi reads its buffer probe where the hot-water one is unread |
| **null**: option off | both trees equal in 4 arms: 4.00, 4.00, 3.02-3.54, 3.02-3.54 |

## 6. Lines against `tests/structure_budgets.json` (*spike*, measured)
| file | + | - | net |
|---|---|---|---|
| `pump_arbiter.py` | 124 | 134 | **-10** |
| `coordinator.py` | 3 | 3 | **0** |
| `arbiter_record.py` | 40 | 4 | +36 |
| `duty_switch.py` | 61 | 3 | +58 |
| `dhw_start.py` | 27 | 0 | +27 |
| `duty_legs.py` | 7 | 0 | +7 |

`tests/structure.py` on the spike: no metric over budget; `module_excess_loc` and `seam_cut_total` improve and must be re-recorded. Payments: `_nudged`, `_sampled`, `_kept`, the sample window and two constants go; `_note_sent` and `_note_stop`, which touch only the record, move to `arbiter_record.py`. The first draft of `_feedback` broke `functions_cc_over_15`: keep the start and running targets as functions of their own; so did the evidence rule as one function in the arbiter. Files gaining lines are all under the module limit.

## Alternatives that lost
- **Return only, no trim**: out in 12 of 12 cells at +/-1 K on both units. **Trim over the ladder**: above.
- **Trim without guards**: 11 of 12 known-limit cells over one start, and 2 extra over two runs. **Trim reset each run**: Flow +1 K out in 5 cells of run 2, against 0.
- **Unsettled class opens the run**: 4404 then stays open on every install with no meter. **Unsettled class closes it, no tank rule**: cuts the charge under way at 45.4 (0.53 of 0.77 kWh), and in a combined mode on a settled class too.
- **Drop inside `_commanded_split`**: moves ten elapsed-interval readers by a current-step fact.
- **`step_supply` on the effective plan**: also measured; saves the switch write, but needs the arbiter's record where only a snapshot is passed.
- Round 1's (retune, supply estimated from the inlet, forcing the charge) stand as rejected there.

## Evidence plan
- `tests/features_plan.py`, failing first: the leg level on a two-leg and a whole step; the opening rule over section 3's rows on both class settings, plus the actual-duty role, the hot-water climate and an `assumed_state` select, which the harness does not attach; the solve's flag and start count on a closed and an open run; 4405's crossing; 4728's check.
- `tests/features_actuation.py`: the law's sign, trim limits and guards, both bounds, start fallback, `cv` missing and on another rung, the stop memory's sign, the lead write, served power's six rows, the stale latch. On the spike 1 of its 207 checks fails, the one that the loop still runs through `desired`; it and the loop checks in `tests/features.py` pin the nudge and are rewritten, saying why. `tests/features.py` stops on both spikes at `_fl_loop_hi`, which calls `_feedback_bounds` with its old signature, so **its later checks have not run on any spike**; the fixer runs them. Before that point it fails only the two watchdog checks that stub `_commanded_power`: they stub `_commanded_split` instead.
- Harnesses at both ends: the finder's four, the arms and the drop harness, landed under `dev/audit/harnesses/`. Acceptance is sections 1 to 3's tables. 4402's command as filed declares Flow on a pump regulating its return: it reads 4.00 after, 3.81 today; the pull request says so and uses `--unit return --cv return --water0 40` (2.51).
- Mutation targets: the law's sign, both clamps, the trim's three guards, the fallback's time test, the opening rule's four terms, section 3's mutants, the switch-off clause, the two-leg test, the interpolation. Goldens: none expected; claim any that moves.
- Text: `strings.json`, six translations, `docs/configuration.md`, read by `tests/doc_claims.py`.

## Order, hot files, carries
After #4859 (touches none of these functions). #4854 edits `_write`, `switch_supply` and `_command_frequency`'s write, not its target line; #4843 none of them. #4855 edits `freq_control.py`, so rebase over it if it lands first; #4851 changes no line of `pump_arbiter.py`. Hot files: section 6's, `freq_control.py`, `strings.json` with translations, `tests/features_actuation.py`.
Carries dr-1 (settled in section 3) to dr-10 stand, and dr-11 is new. After a hot-water leg `cv` is still hot: keep the start target while `flow_anchor.py`'s anchor is in force; not in the spike.
