# Seam: plant model and learners. 53 findings: 50 keep, 1 merge, 2 done

Read at HEAD 080843615d9. File names are under custom_components/heatpump_optimizer/ unless a path says otherwise.
"Closes" means by construction; "no" means the one place is repaired and the class stays possible.

## Order that matters
1. one-steady-house slice 1 (D12-s2-04, high: no plan at all) and cop-fold-fixed-point (D2-s4-01, high) first.
2. snapshot-sensor-health before interval-freeze: refusing more intervals would leave still fewer usable snapshots.
3. learner-declaration before any new learner key; valved-step-cost is re-measured first, since #5045 and #5058 landed after the baseline.

## Mechanisms curing several findings

**learner-declaration** (D2-s4-74, D7-s2-75, D15-s1-76). Owner: fabric_learning (or a small learners.py). L.
One row per persisted learner names its store keys, the sensors it reads, its anchor and its sample count; the swap check, the factory reset and the keys passed to `frozen()` read that row. Closes "a learner reads a sensor its swap or freeze check does not know" only if `frozen()` takes the row, not loose keys; otherwise no.
Files: fabric_learning, thermal_learning, curve_learning, coordinator (`_FACTORY_VOID`), store_schema. Before it: nothing. An id absent from an old store proves no change (`sensor_changed`), so adding keys voids nothing at the upgrade.
First slice S: add the missing keys and the lower-floor key. D15-s1-76 cannot be detected from an id: an owner action or a guide line. Group: none. Harm: swapping a power meter resets the COP; a house whose lower sensor is often stale learns the curve more slowly.

**heat-attribution** (D12-s3-01, D12-s3-72; D15-s2-78 done by #5081). Owner: heat_energy. M.
`attribution()` answers once per interval: seen, a charge the tank shows, asked by the plan, or nobody knows. `unplanned_charge` stops being a second question its callers must remember, and a span keeps "unseen" until it closes, whichever cycle the counter ticks in. Closes misbooking by a forgotten second question.
Files: heat_energy, coordinator (booking, settlement), thermal_learning, draw_range.space_share (a second copy of the no-weight rule). Before it: nothing. Group: R12-SIMPLIFY-P11 touches heat_energy. Harm: a tank warmed by wood or sun while the plan idles must not be booked as electric hot water; keep the external-heat test. Slow counters lose some house-loss spans.

**running-draw-owner** (D2-s4-79, D2-s4-04, D7-s3-04). Owner: draw_range. M.
One function gives the running threshold and one gives the floor with its source (configured or learned); a top is learned only once the floor is learned or the samples lie at more than one load. Closes the two-thresholds class; the censored top is a rule of its own.
Trap: put the new filter in `ask_evidence`, not in `_run_asked`. `floor_evidence` needs asks down to 0.85 x the floor in force, or a learned floor can never come down.
Files: draw_range, running_signal, pump_arbiter (reader). Before it: nothing. Harm: a small inverter pump modulating at 0.25-0.5 kW changes side in start count or heat booking; a pump with a truly low top learns it later.

**one-steady-house** (D12-s2-04, D7-s4-01). Owner: zone_groups for the slab series, one steady solver in valve_store. M (slice 1: S).
One solver takes circuits with their zone and slab flag and returns air and slab; `_settled_groups`, `_nzone_top_equilibrium` and `sysid._held_groups` call it. Two of these three already carry the circuit-to-zone map; the third is the crash. Closes N-index-space-mix for steady states, since callers never hold per-zone arrays.
Slice 1: sum the circuits by zone in `_settled_groups`; ship with a two-zone, two-kind, valve solve test. Files: valve_store, sysid, zone_groups, emitters. Before it: nothing; before R12-ONE-ENGINE and R13-NZONE-FULL-MODEL, which would otherwise carry three copies. Group: R12-ONE-ENGINE overlaps, does not name it. Harm: last-bit drift for valve houses; keep float order or claim the fixtures.

**one-number-reader** (D1-s3-77, D1-s3-86, D1-s3-76, D1-s3-87). Owner: const.finite_float, which exists. M, mechanical.
Each hand-written `try: float(...)` calls `finite_float` or `typed_number`, and a stored record is parsed whole before anything is applied. A check refusing a new try/float closes the class; adding OverflowError to 16 tuples does not.
Files: boost, config_flow, coordinator, debugger, dhw_learning, dhw_planner, diagnosis, duty_legs, emitter_learning, inputs, scenario_offer, thermal_model, accuracy, thermal_learning. Before it: nothing. Group: none. Harm: little; the judge weakened all four, no ordinary house reaches them. Do them as the files are opened.

**valved-step-cost** (D9-s1-02, D14-s3-06, D9-s3-04). Owner: zone_physics. L, measure first.
Walk the sub-steps of a valved span as one array operation, or use an exact tank step that needs no subdivision; re-record the stress row afterwards. Closes: no, a cost ratchet on exact call counts is the barrier. Before it: re-run cycle_calls.py and solve_cpu.py at HEAD; drop the dead `direct_limits` call (D7-s3-75).
Group: R12-ONE-ENGINE-CPU covers the kernel, not the stale row. Harm: small tank (35-100 l) behind a valve is the house helped and the one at risk; a coarser step changes its plan.

**ratchet-resolves-loads** (D7-s1-03, D7-s1-04, D7-s1-74, D7-s3-07, D7-s3-08, D7-s3-11, D7-s3-75, D7-s3-76). Owner: tests/structure.py. M.
The census resolves a name to its module and also counts fields, self attributes, parameters, locals, external imports and foreign private reaches. Delete today's dead members in the same change, record the rest as it stands. Closes dead members for the counted kinds.
Files: tests/structure.py, its budgets, tests/entities.py (row of `learning_freeze.space_evidence`), and the named modules. Before it: nothing. Group: R12-SIMPLIFY-P11 deletes some. Harm: none in a house. New rows are new budgets: first values, not raises. The step figures tests assert on need a returned step record or a named exemption.

**dhw-prune-after-repairs** (D0-s3-01, D0-s2-01 merged, D0-s1-01). Owner: dhw_charges. M.
After `ship_charges`, take steps back dearest first where the walk still holds every need, ceiling and start condition; try the cheaper hour once. Closes "a repair leaves a step a later one made needless", not the trickle seed.
Before it: nothing; group R13-HOT-WATER-STEP should own it and the seed half. Harm: almost no money in a re-planned house (two finders measured that); risks are more starts, a pinned or disinfection step taken away, and solve time. Golden hot-water fixtures drift down in cost.

**feature-off-withdraws** (D12-s1-71, D10-s2-02). Owner: thermal_model.`legionella_cycle_active` and legionella.`_close_disabled`. S.
The property includes `dhw_enabled`, and the disabled path clears both notices; the efficiency notice clears where no reading is configured. Closes the two-predicates class for disinfection; other persistent notices need "the raiser also answers off". Group: R12-OWNER-DISINFECTION-CYCLE has the files open. Harm: four goldens without hot water change; a house turning disinfection off must not lose the record of its last cycle.

**sysid-same-plant** (D7-s2-01, D2-s4-71). Owner: sysid. M.
The sample carries wind and rain and the candidate steps with them, as the passive learner's replay does; the told half-width adds the forecast's error or the run waits for a calm night. Closes "the experiment fits another plant than the plan runs" for weather only.
D2-s4-71: the plan divides by the same wrong COP, so a corrected promise in the field comment is the sound answer unless a measurement says otherwise. Before it: with R13-ONE-ZONE-EXPERIMENT-SIZE, same file. Harm: windy coasts run fewer experiments if nights are refused; prefer carrying the weather.

## Mechanisms curing one finding each

- **cop-fold-fixed-point** D2-s4-01, accuracy. M. A following electrical ask no longer stands in for a following heat ask; without a heat meter the ScaleProbe's verdict is required. Closes no class. Harm: houses with only a power meter learn the COP later, and stay at the configured one where the probe parks.
- **snapshot-sensor-health** D15-s2-72, learning_freeze + coordinator. S. A second answer, "were the sensors sound", reads unusable inputs and fault, not defrost, boost or tail. Harm: a snapshot of a day with a long boost becomes usable; the accuracy tag still guards it.
- **interval-freeze** D7-s2-03, learning_freeze + drift.departed. M. Defrost, external heat, cooling, offline and fault join the supply departures as marks with a last instant, judged against the sample's opening. Closes "read at the cycle instant" for every learner. The finder's loop shows that refusing more does not centre the heat-loss scale: decide fold or refuse per kind with that loop. Harm: an air-source pump defrosting hourly may stop learning in frost.
- **vent-provisional-folds** D7-s2-02, thermal_learning + drift. M, design first. Hold folds while the statistic is above zero. Alone this helps only openings that trip; x1.75 never trips, so its folds would be committed. Harm: a leaky or windy house learns slower.
- **one-standby-fold** D2-s4-02, fabric_learning. S-M. One decay fold for both tanks, measured since the reading last changed. Closes the twin copy. Harm: a tank drawn often offers fewer long quiet spells.
- **save-takes-a-builder** D1-s2-71, store. M. `async_save` takes a function called after the read has landed. Closes N-restore-race for saves. Trap: a save from inside a load must not wait.
- **forward-day-counter** D14-s1-75, drift. S. One helper: a day counts only when later than the last one. Trap: after a clock far ahead is corrected, a plain `>` stalls the counter; clamp as `not_ahead` does.
- **dhw-release-on-every-exit** D2-s4-75, dhw_learning. S. Deferred usage and held falls leave through one release, at every exit. Closes the lost-deferral class there.
- **aperture-seed** D2-s4-73, thermal_learning. S. Seed the means on the first sample. Harm: none seen; values already stored keep their bias until re-learned.
- **loop-reading-store** D17-s2-01, emitters. S-M. `read_fields` names the store of the loop the sensor is in, or none, and the page says so. Harm: a one-zone radiator house keeps no effect, now told.
- **install-asks-owner** D12-s3-71, thermal_model. S. `probe_install` asks the mode in force. freq_control imports thermal_model, so move `stands_down_on_off` beside `declared_modulation`.
- **series-lift-bound** D2-s1-71, valve_store. S-M. No negative draw from the store; a capped source never gives less than no source. Only houses with a second source in series.
- **coupling-text** D2-s1-76. S, text. **one-step-state** D2-s1-01, zone_groups. S: one group returns its own temperature. R12-ONE-ENGINE would close it.
- **coupling-off-loop** D14-s1-72, flow_lift. S: take loss and draw without a model step, or send it to the worker. 0.88 ms a cycle; refusing it is defensible.
- **card-reads-running** D7-s3-03. S: the card reads the published `heat_pump_on`. Belongs to the card's owner.
- **effective-plan** D16-s2-72. M: the supply half and the arbiter read one served plan. Belongs to the arbiter's owner, R12-SEAM-actuation-feedback-P2.
- **archscore-literal-clones** D7-s4-72. S, tools only. **replay-one-id-map** D15-s2-02. S-M, debugger + replay_doc: one renaming for the whole bundle, or the tool maps the stores before seeding.

## Rules or facts with two owners
- Slab series ua*k/(ua+k): sysid.py:241, :279; valve_store.py:833, :843, :1043; emitters.py:674.
- Compressor runs by the meter: draw_range.py:755 and :778. By the plan: const.py:2136 and www/heatpump-optimizer-card.js:8201.
- Tank standby law: dhw_learning.py:346 and fabric_learning.py:234.
- A stored ratio nothing was learned for gives way: thermal_learning.py `_gives_way` and dhw_learning.py:303 `superseded`; #5075 joined three learners, not the hot-water one.
- "No ask means space": draw_range.py:790 and heat_energy.py:344.
- Space evidence: learning_freeze.py:136 (dead) and thermal_learning.py:1511.
- Frequency control in force: freq_control.py:85 and thermal_model.py:1536.
- Disinfection runs here: thermal_model.py:348, and the same with `dhw_enabled` at legionella.py:86, :732, :883, :938 and legionella_notices.py:69, :128.
- Which state belongs to which learner: fabric_learning.py SENSOR_LEARNERS, coordinator.py `_FACTORY_VOID`, and the keys at each `frozen()` call.
- Defrost in the interval: coordinator.py:2574 (now) and thermal_learning.py:661, :1069 (window).

## Refactorings worth doing without a finding
1. One steady-state solver. Deleted: the bodies of `_nzone_top_equilibrium`, `_held_linear_terms`, the loop in `_held_groups`, `_zone_balance`'s series line, `_curve_circuits`' formula.
2. One learner declaration. Deleted: SENSOR_LEARNERS, `_FACTORY_VOID`'s key list, four anchor constants with their `_needs_anchor_save` arms, `StandbyCooling.superseded`.
3. The model's step returns a record of its figures. Deleted: the `_step_*` and `_last_store_below_refused` attributes, the resets at thermal_model.py:3364, and `copy.copy(model)` in flow_lift.coupling_sample. Watch the cost of the one-zone step.

## Not read
Findings were read through find.py's source with long fields cut at 800 characters. Not opened: the finders' harnesses, tests/structure.py beyond `const_names_read`, tools/audit/archscore, tests/replay.py and tests/stress.py beyond a search, the full hot-water planner, zone_learning, hybrid_source, room_source, defrost, and most of config_flow, optimizer and the card. No number was measured here; all come from the register. Sizes are judgement.
