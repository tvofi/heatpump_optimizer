# R12-OWNER-CIRCULATION-PLANNING: the plan decides when the heating water moves

Size L. No finder harness: owner report. Evidence: the brief, inbox notes 1 to 4, and this note's probes (`proto/`, `bash proto/run.sh`).
Read at `origin/main` `dc1c2124` (v11.0.8) and `design/r12-owner-emitter-conductance` `7c813fbe`, whose review says `revise`: re-read it before building.

**In short**

- **The plan does not know that the pump stops.** Today's rule stops the water; the plan goes on heating the rooms from the tank. In the 12 probe cases the water stands 14 to 23 h of the day, in which the plan draws 24 to 40 kWh from the tank (`proto/rail.out`).
- **The cure proposed in the emitter note is refused**: keeping the pump on while the model draws heat. Against today it overshoots in 8 of 36 rows and is longer under the minimum in 12.
- **The cure here**: the plan is told when the water stands still, and then chooses. Summed over 36 rows, hours under the minimum fall from 74 to 10.
- **It is not yet clean, so it is gated.** 23 of 36 rows are still worse than today in at least one measure, mostly small. Under the owner's rule (note 4) such a setup stays as today until the closed-loop harness of section 7 shows it clean.
- **The owner's case**: a driven heat curve no longer forces the pump on where a tank stands between it and the heat pump. Overshoot against that pump: 9.6 to 0.6 K, summed; no row higher or longer under the minimum, but 4 rows cost more, and the pump now starts.
- Without a pump entity, nothing changes: same plans, same writes.

## 1. Owner

`pump_schedule.py` owns the one decision, for the plan and for the write. It stays pure. `circulation.py` writes and hands back, `optimizer.py` scores, `thermal_model.py` and `valve_store.py` only read a number per step.

New there, in words: a *flow mask* (one number per step, 1 moves, 0 stands), the steps where the pump must run, and the candidate masks.

## 2. Model: what a standing pump means

- The per-step series the physics reads (`WeatherSeries`) gets one more optional series, the space flow. `simulate_step` gets the step's value. None: the code of today, bit for bit.
- It multiplies the drawn heat where `emitter_factor` does today: `single_valve_rates`, `_valve_two_zone_delivery`, the direct slab's circuit, and a second source in series. The batch twin `_valve_two_zone_batch` has no such factor and gets it, with the bitwise-parity test.
- With 0 the tank loses only its standing loss. The slab goes on heating its room: that term does not pass the valve and is untouched.
- Water standing in the pipes is left out: 20 to 40 litres hold under 1 kWh, and it ends up in the rooms. Named as a limit, not modelled.
- No valve: the model has no store to keep heat in, so no mask is offered (section 6).

## 3. What the solver chooses

After the power solve and the valve's hold candidate, in the same place and form as `_derive_hold_schedule`:

1. **First, tell it.** The solve carries the mask of today's rule. The probe walked it on a first solve with the pump on, then solved again; the fixer may walk it on the last plan instead, which is not measured. This alone gives the improvement above.
2. **Then, choose.** Candidates: the warmest zone over the target, over its middle, and under the top of the band; and never stopping. Each is a closed-loop walk of at least 30 min per state, at most 6 stops a day. They are ranked at fixed power; the best is solved once more.
3. **Adopt** by `_better_objective`, so money and comfort in one number, and only when at least 10 % better than today's rule. The margin is measured: at 1z-cool "never stop" scored 5 % better in the plan and did worse in the plant.

**Said plainly:** in these 12 plans no candidate passed the margin. The gain shown is step 1 and section 4's curve rule. Step 2 is built last, and only if the harness finds rows where it earns its solve. Ranking at fixed power is not measured either.

A pump start has no price in the settings. The dwell, the cap and the margin stand in for it. The pump's own electricity is not counted; that errs towards running.

## 4. When it must run

Pinned into the mask before scoring, and asked again at every write. The first true line wins.

| Reason | Tank between (a valve layout) | No tank known |
|---|---|---|
| Outdoor unread, below 0 °C now, or forecast below 0 °C within the stop and 12 h after | run | run |
| Any zone unread or older than its limit; any zone within 0.3 K of its floor | run | run |
| Tank within 3 K of its maximum, or wood tank within 3 K of its own, until 6 K under | run: the rooms are the only way out | run |
| Fault hold, no plan, plan stale, boost | run, or handed back as today | same |
| Second source lifting the flow | run | run |
| Heat pump running, or planned now or next | not needed: it charges the tank with its own pump | **run**: its minimum flow |
| Defrost | not needed: heat comes from the tank | **run** |
| Heat curve driven | **not needed** | run |
| Stopped for 24 h | run 10 min, against seizing | same |

**One live stop besides**, tank between only: a zone within 0.2 K of the band's top stops the pump, unless a line above says run. The probe's result includes it.

**Why the curve forces it on today** (question 4): `_async_drive_pumps` cannot tell whether the pump is the heat pump's own flow. If it is, moving the curve without water trips the unit. Behind a tank the curve only sets how hot the tank gets.

**Which plumbing it is** needs no new question. `topology_layout` stores it: `single_tank_valve`, `two_tank_4way` and `valve_upper_direct_slab` have the tank between. `no_valve` does not say, so the pump runs as today. A buffer thermometer alone is not enough proof.

## 5. The 4-way valve, the learners, handing back

**4-way valve (question 5, as corrected by note 2).** It is not a fault and nothing is shown to the user. Above its set point it gives return water, and the return also meets the bottom of both stores. The stored layout tells it apart: only `two_tank_4way` is drawn with a 4-way valve. The outlet is then no colder than the store less a learned drop. Learned from `valve_outlet_temp_entity` against the store while the room is over the set point and the pump runs: windows of 30 min, three days before use, within 0 to 30 K. Not learned: today's law, no guess. On a 3-way valve the same reading learns that nothing passes. The emitter group's Part 4 corrects the curve below the set point; a sample belongs to one of the two, by that line.

**Learners (question 6).** A new fact in `learning_freeze.py`, read from the entity, never from the command.

| The pump in the interval | What happens |
|---|---|
| On throughout, or no entity | As today |
| Still throughout | `_replay_step` gets flow 0, so house loss and gains go on learning. Tank standing loss: its best window. `SPACE_HEAT`, `METERED_SPACE_HEAT` and `DELIVERED_RATIO`: refused |
| Changed inside, or unread | `ROOM_AIR`, `STORE`, `SPACE_HEAT`, `METERED_SPACE_HEAT`, `DELIVERED_RATIO`: refused |

`slab_seed.loop_stopped` already refuses the return reading and stays. The emitter learner voids its window by the same fact.

**Handing back (question 7).** `off_restore.py` stays the owner; Off, unload, stale plan and cooling work today.

- **Home Assistant stops**: nothing hands back today; the only stop listener is the worker's. New: the space pump is handed back on stop, if it was told to stand.
- **Restart**: the record of the state before is stored and is only captured once, so the user's own state survives. The first cycle has no plan and says run.
- **Power cut**: nothing can be sent. The relay keeps what its maker chose. The 12 h frost look-ahead limits the harm; the page's help text asks for a relay that comes back on.

## 6. Setups

From `python3 -I tools/audit/enumerate.py d12-cells --pairs` (236 levels, 27 477 pairs by `check_scopes.py --population`). P: plant harness, section 7. Every row also carries the null of no pump entity.

| Setup | What the feature does | Test |
|---|---|---|
| No pump entity, any install | Nothing. Plans and writes byte-identical | goldens; solve and write digest |
| `no_valve`; any buffer thermometer; one or two zones | As today, by name: no store in the model | same digest |
| `single_tank_valve`, one zone, radiators / floor | Plans | P |
| Same, two zones, each of the four emitter pairs | One mask, both zones in the walk; warmest stops, coldest starts | P |
| Radiators and floor in one zone | Plans; both circuits stand | P, after the emitter group's Part 2 |
| `valve_upper_direct_slab` | Plans; the direct slab stands too, though no valve shuts it | P, own row |
| `two_tank_4way`, separate / joined tanks | Plans; the learned drop; both tanks keep their heat | P, drop learned and not |
| `slab_shunt` | Not selectable: refused by the form today | none needed |
| Combi store, each of three exchangers | Plans; the coil draws from a store that stays hotter | P with draws: hot water no worse |
| Hot water off; own hot-water tank | No contact: its pump is another entity | P, one row each |
| Wood furnace, own tank or into the buffer | Plans; over-temperature runs the pump | P with a burn to the maximum |
| Second source in the flow / in a room | Runs while it lifts / plans, its heat is in the walk | P, one row each |
| `mixing_valve_mode` manual, smart_read, smart_write | Plans in all; it needs no write to the valve | P, one row each |
| smart_write with a hold schedule | Pair row: the mask is walked on the adopted hold | P |
| Curve offset / persistent, supply set point, frequency, on/off, power switch | Plans; the actuator is not touched | P per kind: starts of the heat pump no worse |
| Duty mode off, observe | Off and unwritten as today; observe: the plan knows the pump, no write | digest |
| Mode off; cooling season | No write; handed back | write test |
| Mode boost, comfort, economy | Boost runs; the others plan | P |
| Any zone sensor, outdoor sensor or buffer thermometer missing or lost | Run / run / the model's own tank, as today; over-temperature unread: run | write test per sensor |
| Valve outlet missing | Today's valve law | null of section 5 |
| Heat or flow meter, with and without | Learners per section 5 | features_cycle |
| Pump entity without a reading | Commands go on, learners refuse | write test |
| Thermostats closing zones | Not in the settings today: as today | carry |
| Zone groups, one pump | Not on main: as today until they are; then one mask over all groups | carry |
| Zone groups, one pump per zone | Refused until a group can name its pump; then one mask per group, chosen in turn, others held | carry |

## 7. Evidence for the fixer

- **Failing test first**: `tests/features_plan.py`: a valve house, hot tank, pump entity set. Heat drawn in the steps `space_pump_should_run` stops must be 0. Today it is not. Null: no entity, same digest.
- **Harness**: extend `proto/plant.py` into a closed loop, new solve every 15 min, still without `ThermalModel` in the plant, as a file in `dev/audit/harnesses/`, classified in `tests/closure.py`. It runs every P row before and after: hours under the minimum, highest overshoot, cost with the end heat priced, pump and heat pump starts, hot water. Pairs share their plant draws, so the null moves by 0.
- **Admission**: a setup whose row is worse than the null stays as today, by an explicit list in `pump_schedule.py`, and the note on that list says which measure failed.
- **Goldens**: none may move; no fixture has the pump entity except `tests/golden/config_flow.json`, whose fields do not change.
- **Mutations**: the flow factor in both twins; each line of section 4; the margin; the dwell; the learner table; the hand-back on stop.
- **Siblings** (`grep -rn "simulate_step(\|simulate_trajectory"`): `optimizer.py` (space, hot-water, repair and baseline walks), `dhw_planner.py`, `coordinator.py` `_replay_step`, `sysid.py`, `away.py`, `topology.py` `_advisor_replay`, `diagnosis.py`, `flow_lift.py`. The solver's walks and the replay take the mask. The baseline takes today's rule, or savings would be claimed for it. The other four are forecasts of a running pump: as today, each named in the test.

**Measured here**, one day, 12 plans, 3-way and 4-way plant, 36 rows, 4 °C to 12 °C (`proto/plant.out`, `proto/count.out`). Sums:

| | curve always driven | today's rule | emitter note's cure | this design |
|---|---|---|---|---|
| Hours under the minimum | 65.2 | 74.2 | 65.1 | **10.1** |
| Overshoot over 23 °C, K | 9.6 | 0.0 | 9.6 | 0.6 |
| Cost, end heat at the mean price | -200.9 | -218.6 | -200.9 | -236.9 |
| Cost, end heat at the cheap quarter | 16.1 | 7.4 | 16.2 | 10.0 |
| Pump starts, mean of 36 rows | 0 | 8.7 | 0.7 | 6.8 |

Against today, worse rows by measure: under the minimum 0, overshoot 2 (0.35 and 0.22 K, one zone, radiators, 4-way), cost 8 or 9 depending on how end heat is priced, starts 7. In one overshoot row the plan believed the wrong valve, in the other it knew the 4-way valve but not the 4 K drop. The two cost figures disagree in sign for some rows, so the harness must price end heat by what it costs to make again, and show both.

## 8. Rejected

- **The rail follows the model's draw** (emitter note, section 3): overshoot in 8 rows, longer under the minimum in 12, dearer in 10 or 24 by how end heat is priced. It turns a planning error into real overshoot.
- **A valve target far below the rooms as the stop signal**: it works in the probe with no new input, but the direct slab ignores the valve and a stop would read as a set point in every table.
- **A binary variable in the solver**: L-BFGS-B has none, and each step would double the runs. The hold candidate's pattern exists and is bounded.
- **A new question about the plumbing**: the layout already answers it.

## 9. Order, hot files, carries

1. **Part 1**: the flow series, the mask of today's rule in the plan, the learner fact. After R12-OWNER-EMITTER-CONDUCTANCE part 1.
2. **Part 2**: section 4 with the curve rule, hand-back on stop.
3. **Part 3**: the 4-way drop. After that group's Part 4.
4. **Part 4**: free choice, only if the harness shows rows it wins.

Each part passes the harness alone. Hot: `optimizer.py`, `thermal_model.py`, `valve_store.py`, `coordinator.py` (one slot each part). `circulation.py` is also claimed by R12-SEAM-actuation-lifecycle, and `optimizer.py` by R12-SEAM-solver-objective: serial with both.

- decision: owner. Below 0 °C the pump always runs, so in deep winter this saves nothing. If all heating pipes lie inside heated rooms, a setting could lift that. Recommended: later, off by default.
- decision: owner. Is a setup with fewer cold hours but slightly more cost worse in the sense of note 4? This note says yes, and keeps it as today.
- Carry: R12-OWNER-EMITTER-CONDUCTANCE (item ocp-1): do not build the rail of its section 3. `water_moves` per zone is this group's mask; between 0 and 1 is not used.
- Carry: R12-NZONE-PHYSICS (item ocp-2): the zone step needs the same flow number per group.
- Carry: R12-NZONE-CONFIG-FLOW (item ocp-3): a pump entity per group, and a thermostat's closing.

**Not run**: any product test suite, the closed loop, hot water, wood, combi, direct slab, second source, frost, the learners, the drop's learning, ranking at fixed power, a Raspberry Pi's solve time (here 1 to 5 s for one more solve in mild weather, up to 98 s for one solve in a cold case with a small tank, where the frost rule offers no mask). This note is longer than the contract's two pages: note 3 asks for the full matrix. The probe plant is mine and simple: one-node tank, parameters within 15 % of the planner's, a 4-way valve as store less 4 K.
