# Actuation seam: survey

Read at 080843615d9 (origin/main is the same commit). 40 findings: 37 keep, 2 merge, 1 refuse, 0 done. Nothing that merged since the baseline touches the write modules; `git diff 9b111749abb..HEAD` shows only `inputs.py` and `coordinator.py` among them, neither at a named line.
Five mechanisms carry 28 findings: write-door (9), hold-ledger (7), house-reach (4), one-step-pass (4), boost-one-truth (4). The rest are small.

Build order: write-door, hold-ledger, one-step-pass, house-reach. timed-wish and boost-one-truth go together and can run beside the first two. pump-down-to-plan waits for the climb hotfix and for write-door.
Sizes are my judgement from reading, not a measurement.

## Mechanisms

**write-door** (D16-s1-06, D16-s1-75, D16-s1-76, D16-s1-77, D16-s2-02, D16-s2-75, D16-s2-76, D16-s3-78, D10-s1-01)
- Owner: a new `write_door.py`, above `inputs.py` and `off_restore.py`, below every writer.
- Change: one `send(entry, key, entity, value, band)` that puts the value on the entity's grid inside the caller's band (refusing crossed ends), asks `delivers_to`, arms, calls, and only then records the value sent. It answers landed, held or owed, compares the record with the reading, resends within a bound, and logs through `log_held`.
- Closes by construction: N-record-before-send, N-log-flood for writes, and the lost-command half of N-unreleased-hold, if a tree check refuses `services.async_call` outside the door. The off-grid half of N-step-grid too.
- Size L, two pull requests: (a) valve, frequency, circulation, heat curve and MQTT; (b) arbiter slots, power switch, mode return, disinfection.
- Files: pump_arbiter, heat_curve, mixing_valve, circulation, freq_control, disinfection, pump_mode, supply_hold, inputs, coordinator (`_command_valve_target`, `_command_frequency`, `async_publish_ecl110_command`).
- Before it: the climb hotfix (it edits `_note_sent` and `_feedback`).
- Roster: none. R12-CLASS-CLOSE-PRODUCT holds old class roll-ups only.
- Harm: a slow device (reads the old value for up to 90 s) gets a second write if the grace is one number for all, so keep the grace per writer. No feedback (MQTT topic, assumed state): never resend on a missing or `unknown` reading. A circulation relay that a person switches by hand now gets switched back: bound the resends per day and say so in the docs. EEPROM-backed heat curve: keep its daily budget and dwell in front of the door.

**hold-ledger** (D16-s3-01, D16-s3-74, D16-s3-02, D16-s3-03, D16-s3-06, D16-s3-71, D16-s3-76)
- Owner: `off_restore.py`.
- Change: every armed entry, row slots included, records entity, value before and value written, one entry per entity. One table says which exits return each key (off, unload, remove, stop, stale plan, cooling, re-pointed, no longer driven, fault cleared); each cycle compares the armed set with what the runtime still drives and returns the rest, each entry tried on its own.
- Closes N-unreleased-hold by construction for entities written through the door: an entry leaves the ledger only when its own entity reads or took the value. "No value to name" is owed, never restored.
- Size L. Files: off_restore, arbiter_record (`night_before`), pump_arbiter (`_release_row`, `_return_own`, `_held_back`, `baseline_row`), fault_hold (`_RELEASED_HOLDING`), supply_hold, boost (`cool_off`), number_restore, store_schema.
- Before it: write-door (b). Needs a store migration: today's None entries carry no entity, so adopt the entity the config names at the first load and say so in the log.
- Roster: none.
- Harm: cooling house: returning the power switch to on must yield to a full block (`boost.supply_link`), or the two write against each other each cycle. Fault alarm standing: nothing returned until it clears. An entity deleted for good stays owed: end it after a bounded time with a repair that names the value, as `disinfection.release` does. Two zones, combi: no special case found.

**one-step-pass** (D16-s2-01, D15-s3-05, D16-s2-04, D16-s2-74)
- Owner: `pump_arbiter.supply_tick`, as the one step pass.
- Change: one ticker in the cycle's own order: re-cut the action, arbiter row, power switch, then the tail; `apply`'s own interval timer goes. Readers of "which duty can the pump serve" ask one function that honours `mode_owned`, and a write refused by the live mode is owed to the next minute.
- Closes N-stale-step-actuation for the writers in the pass; not for readers outside it (sensors).
- Size M. Files: pump_arbiter, coordinator (`_commanded_split`, the legionella wiring at 2963), pump_signals, legionella, disinfection.
- Before it: write-door, for the owed answer. The late-quarter hotfix (fcb785fcfb) changes `arbiter_inputs` and `served_leg`; rebase on it.
- Roster: R12-OWNER-DISINFECTION-CYCLE owns the disinfection hold; D16-s2-04 can go there alone if that group is re-opened first.
- Harm: slow device: a disinfection switch that only accepts ON in a hot-water mode would use up its two tries while the mode is still changing, so ask the live select, not our record. No mode feedback: fall back to the record after the grace. The learners share `_commanded_split`: their own null control, or a hot-water leg is learned as house heat.

**house-reach** (D12-s1-01, D16-s1-01, D16-s1-02, D17-s1-02)
- Owner: a small frozen record built once per pass beside `ArbiterInputs`: has hot water, can be stopped, mode options offered, curve driven.
- Change: every row function takes its facts from that record instead of testing entities itself; "no switch" means the pump runs, "no hot water" means no hot-water slot is written, and a select with no combined mode has a stated baseline (the mode read before the first write).
- Closes by construction only for the row; the same facts are re-derived in the optimizer. Extend `tests/generality_matrix.py` (R12-OWNER-SETUP-TESTS) with the four facts.
- Size M. Files: pump_arbiter, pump_schedule, circulation, heat_curve, docs/configuration.md (the idle row).
- Before it: hold-ledger (the value before the first write, and the hand-back when hot water is switched off).
- Harm: a house with hot water off but a tank the pump still heats: after the change nobody guards the legionella cycle there; say so in the option's text. No switch: gating the tank on every idle step can leave it cold if the plan is idle for long, so keep the tank minimum above the gate. Pausing the space pump with no curve: two zones and floor loops need the room floors checked per zone.

**boost-one-truth** (D12-s3-02, D17-s3-03, D8-s1-02, D16-s1-03)
- Owner: `boost.overlay`, and the fixed modes through it.
- Change: the action that is published, booked and written is computed once from the plan, the wish and what the pump can do now: nothing in Off, nothing a person's pump mode blocks, one shared maximum for both circuits. Refuse a press in Off with a message.
- Closes: booked equals commanded. The booking still trusts the plan where no meter exists (plan item `plan-word-as-measurement`).
- Size M. Files: boost, coordinator (`_fixed_mode_action`), services, switch, pump_arbiter (`_boost_ceiling_c`), README, docs/dashboard-card.md.
- Before it: none; best in one group with timed-wish.
- Harm: a pump that does run both duties at once (combi, `ModeCapability.concurrent`) has the same one maximum, so sharing is right there too. Above 70 C: a generic number helper gets the heating ceiling, not its own top.

**timed-wish** (D12-s3-74): see the section below. Size L with the store migration, M for the finding alone.

**measured-floors** (D17-s3-71, D17-s3-02)
- Owner: `ArbiterInputs`, a `tank_c()` beside `room_c()`, and the coordinator's `_floor_rails` handed in for the room.
- Change: a block is held off by the same floor the plan uses, per zone, and only on a measured reading. `supply_hold.tank_reason` and the tank test in `boost._dhw_floor` become one call of `store_short_of_tap`.
- Closes: P2 for these two floors. Size S. Files: boost, supply_hold, pump_arbiter, coordinator, README. Before it: none.
- Harm: no tank probe: a hot-water block now holds with nobody watching the tank; the legionella floor stays. Higher room floor: a block ends earlier than today.

**pump-down-to-plan** (D16-s2-71, and plan item `plan:pump-down-to-plan`)
- Owner: the power loop, moved out of `pump_arbiter.py` into its own module first.
- Change: when the entity's step is coarser than 0.3 K and the pump draws over its plan, either write one step under the water where the stop hysteresis is read and wider than that step plus the sensor's, or tell the planner the lowest level this pump can hold there so the plan stops asking for less. The second needs no write and is the safe default.
- Closes nothing by construction. Size L, design note first. Files: pump_arbiter, arbiter_record, freq_control, optimizer.
- Before it: the climb hotfix merged and a week of its own behaviour; write-door.
- Roster: R12-SEAM-actuation-feedback-P2 (four notes failed) and R13-HOTFIX-LIVE-1. One group should own both halves.
- Harm: one step under the water stops a compressor with a narrow hysteresis, so it starts again and again. Slow or whole-degree sensor: the loop cannot see the step it made. Return-target controllers react the other way round in time.

**Small, independent (all S)**
- notice-per-entry (D10-s2-71): `issues.py` adds the entry to every id, `_HOLDERS` and its re-raise go. Files: issues, repairs, scenario_offer, coordinator, fault_hold. Needs a one-time clear of the old ids. Two heat pumps only.
- age-not-ahead (D1-s2-74): the three helpers use `drift.not_ahead`. Files: legionella, coordinator. None for the legionella age would silence the cycle.
- one-reader (D14-s3-02): see two owners. Files: pump_arbiter, fault_hold, inputs.
- tick-in-entry-tasks (D1-s1-78): `watch_tank` takes `tasks.run`. A tree check that every interval callback does closes the class.
- event-saved (D17-s1-04), one-clamp (D7-s3-79), typed-entry (D10-s3-01): ride with a group that holds the file.

## Two owners met
- Hot-water level 0.8 x max: boost.py:639, coordinator.py:3208, dhw_charges.py:260 (only the last knows the pump's minimum).
- "The tank is too cold": thermal_model.py:2189 `store_short_of_tap`, supply_hold.py:130, boost.py:1148.
- Economy floor: zone_solver.py:105, optimizer.py:2844, boost.py:1160.
- "The mode blocks a duty": pump_signals.py:353 and :363 against coordinator.py:3498.
- "The power switch is owed back on": off_restore's SUPPLY entry against `boost.BoostState.cool_off` (boost.py `supply_link`).
- Value before the first write: off_restore's armed entry against `ArbiterState.night_before`.
- The entity reader: inputs.py:1174, pump_arbiter.py:617, fault_hold.py:91.
- Grace and retry after a write: pump_arbiter.py:243 and :271 (20 s, 5 min) against heat_curve.py:96 and :98 (90 s, 6 h). Different devices may justify two values; nothing says so in one place.
- "The curve is driven": heat_curve.py:134 against pump_schedule.py `space_pump_follows`.

## Refactorings worth doing without a finding
1. One write door. Deleted: the dedupe, arm, send and record tails of `ValveTarget.command`, `FrequencyWatchdog.command`, `circulation.command`, `heat_curve._decide` and `_send`, `pump_mode.write_mode`, `disinfection._write`, and the send half of `pump_arbiter._write` and `switch_supply`.
2. One hold ledger. Deleted: `night_before`, `keep_own`, `returned`, `_return_own`, `cool_off`, `_RELEASED_HOLDING`, and the five registration dictionaries in off_restore (`_STALE`, `_COOLING_RESTORES`, `_STOP_RESTORES`, `_BEFORE_STOP`, `_KEEPS`) in favour of one table.
3. `pump_arbiter.py` (2344 lines) split: power loop and set-point map out to their own modules, row and pass stay. Nothing deleted, so do it only as the first step of pump-down-to-plan. `boost.py` also keeps the stores of the solve pace, the room source and the hybrid source: move them to their owners.

## One timed wish
- Where: a new pure module `wishes.py`: one record (kind, channel, value, start, end), kinds boost, block, room target, hot water by, pause. One store per entry, one owner of "has it ended", a timer set for the end, so nothing waits for the next cycle.
- The end is stored as an instant together with the length, so a clock set back cannot stretch it; what ended while Home Assistant was down is settled at load, before any press.
- Where each acts: boost and block stay an overlay on the plan; the room target must reach the solver's comfort band and hot-water-by its demand windows, or the plan works against them; pause is the mode Off with a return to the mode before, through hold-ledger's off exit.
- Replaces: `BoostState.until`, `length`, `blocked`, `block_length` with `_slots`, `_expire_one`, `_set_blocked`, `restore_boost`, `_restore_block`, `_restored_length`. The learners' settling tail stays, as its own record. Today `async_set_target_temperature` writes the options and reloads the entry: a timed target must not.
- Leave alone at first: the manual plan (`manual_plan.ManualOverride`, its own pins and store) and the away return time. Both already survive a restart; move only their end test later.
- Risk: a pause that ends while Home Assistant is down must resume at start; a cold house must end a pause (the block's floors apply). Needs hold-ledger first for the pause alone.

## Doubts and what I did not read
- D2-s2-01 (issue 5255): the code at the baseline already compares all four corners, yet the judge records 10.487 % and 0 when perturbed. I ran nothing, so I cannot explain that number. Re-run before closing.
- D16-s1-06: resend rather than adopt is my reading of a recorded rule for the pump; for the circulation pumps and the valve no ruling was found.
- Not read: early_cutoff, frost_hold, duty_switch, flow_anchor, draw_range and dhw_start beyond the lines a finding led to; legionella_notices; most of legionella, defrost and pump_signals; the optimizer; the card; tests; the other seats' answers. The finders' harnesses were not opened except D2-s2-01's. From the two hotfixes: production code in part, no tests.
