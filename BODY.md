On a water set-point in whole or half degrees a pump comes down only while the set-point is under its water. Where the step has no value there, the run stays at what it draws, and the plan asked for less again every half hour. Now the plan takes that level up for the run in hand: it keeps the run at it, or stops it. No new value is written to the pump.

Closes #5064: the plan follows a run that stands at one draw. The pump does not come down, and a draw that climbs in each run stays as it is.

Follows the approved design `design/r13-power-loop` at `f118441ebad4`, in its order.

## What changes for a house

- **Only where the pump follows a water set-point in steps and a power meter reads it.** After 15 minutes over the plan, with no value left that asks for less, the draw is the level of this run. It ends when the pump stops, when the draw moves more than 15 % off it, or when no pass has come for three minutes. Nothing is stored or learned.
- **The plan books that level or a stop**: fewer hours at a higher level. A radiator house may start once more a day; the compressor start cost weighs against it. `docs/configuration.md` says so.
- **A power limit wins.** One step of the horizon limited under the level, and the plan is the house's own, as today.
- **The minimum temperature wins.** A plan on a level that goes more than 0.05 °C under it is solved beside the house's own, and the one that stays closer ships.
- **A slow machine does not push the pump.** Until the plan lands, the run counts at the level it draws; where it lands, heating is asked for what was booked. A run that ends before the landing leaves the next plan the house's own.
- **An ask about now** is solved on the level of the plan it is compared with. Price tiles, held starts and the fuse advisor stay the house's own; the advisor keeps its date while the plan in force is on a level.
- **The learners do not take a copied ask as evidence**: the draw range, the COP scale and, beyond the design, the defrost derate that is read off drawn over asked.

## Shape

- `power_loop` is new and pure: the run, the sensor's offset, the last stop on a kept value, and the level. The arbiter reads one `LoopPass`, hands it over and writes the answer.
- `solve_record.run_level` says whether a solve takes the level, `on_level` what such a solve is. Without a level both hand back the same objects.
- Of the design's three landing rules the mean rule came first. The other two are kept, each with a failing test of its own.

## Head

`a8eb6e05bacb2da6925f3d3fe6d2c13d57388e21`

## Figures

The finder's harness, ported to the module the loop lives in now; base `3e772162f0`, a fixed plan of 2.0 kW:

| step | draw over the plan, base and head | draw over the lowest level the next solve may book, base | head |
|---|---|---|---|
| 0.1 K | 0.080 kW | 0.080 | 0.080 |
| 0.5 K | 0.600 kW | 0.600 | 0.120 |
| 1 K | 0.960 kW | 0.960 | 0.120 |

Its perturbation, the lower bound of the target left out, reads 0.164 kW for 0.960 at both ends. The loop's writes do not change, so its own figure does not either.

- this table: `python3 dev/audit/harnesses/r13_power_loop_step.py`
- what a plan asks where it lands, 3.2 kW held and 0.6 asked before, solves of 0, 60, 180 and 400 s asked at minute 5 and 10: 3.2 in all eight; without the rules 4.93 (60 s, minute 5) and 3.53 (400 s, minute 10): `python3 tests/features_plan.py`
- the same with the real solver, a floor house and radiators, 24 solves (the design's `rpl_lead.py`): the most a plan on a level asks over it and over what it booked is 0.0 kW, 1.733 without the rules; every row is the design's own
- when a run holds a level, and when none: `python3 tests/features_actuation.py`
- the learners: with 90 % copied intervals a pump that ignores its ask reads `does_not_follow` on the others; counted as asks, the same intervals do not: `python3 tests/features_inputs.py`
- the structure table, two rows lower and none raised: `python3 tests/structure.py`

Architecture score against the joined base (hold ledger and write door): dS +0.0000. No budget raised.

## Mutation proof

Each of the three landing rules in `solve_lead.py` put back to the base's line, in a copy of the tree, and the plan section's checks run:

- the mean kept on a level: red "on a level a plan that books more than it asks for what it booked" (2.78 asked for 2.15 booked)
- the part that is over counted at the level: red "what the pump runs until the plan lands counts at the level it holds", and the one below
- a run that ends before the landing: red "a run that the plan in force stops, or turns to hot water, before the next plan lands leaves that plan the house's own"

133 mutation sites of the lines this change adds or moves are killed and pinned, two are triaged as equivalent, none is left: `python3 tests/mutation_table.py --scope changed --max 0`.

## Unpinned sites

All of them stand on lines of the write door (R13-SEAM-WRITE-DOOR), merged in below this change; that group pins them, and they leave this list once it is on main.

- `custom_components/heatpump_optimizer/arbiter_record.py:171 BOOLOP`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/arbiter_record.py:171 RETURN_DEL`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/circulation.py:128 RETURN_DEL`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/early_cutoff.py:319 CMP_BOUND`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/early_cutoff.py:319 GUARD_OFF`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/mixing_valve.py:256 RETURN_DEL`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/off_restore.py:816 RETURN_DEL`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/off_restore.py:832 GUARD_OFF`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/write_door.py:56 BOOLOP`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/write_door.py:56 CMP_BOUND`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/write_door.py:56 RETURN_DEL`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/write_door.py:75 BOOLOP`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/write_door.py:75 GUARD_OFF`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/write_record.py:98 GUARD_OFF`: the write door's, pinned by its own branch
- `custom_components/heatpump_optimizer/write_record.py:155 GUARD_OFF`: the write door's, pinned by its own branch

## Null control

- 57 golden scenarios, this tree against the joined hold ledger and write door: byte-identical. No house in them has a live loop run: `python3 tests/env_drift.py --all`.
- The move of the loop: 150 closed loops of two hours, 18,000 minutes, over steps of 0.1 to 2 K, sensor steps, offsets, hysteresis, a hot-water start, a kill, a restart and a meter gone dark: every minute's draw, water, register and offset is equal to the base, `repr` for `repr`. That driver is the design's `same_writes.py`.
- With a step of 0.1 K, the option off, no power meter, or a room set-point: no pass of 238 holds a level; in whole degrees 133 do.

## Known limits

1. **A refused level can still push.** Under a limit below the level, the part of a step that is over counts at the old ask, so that solve may ask for more where it lands, as before this change. `run_level` says it.
2. **The level binds the whole horizon**: later runs and hot water are booked from it too, until the first solve after the stop.
3. **A draw that climbs in each run never holds a level.** Carry: dismissed: the design's open point, no loss against today
4. **The 15 minutes are one plan step, chosen and not swept.** Carry: dismissed: named in the design, a rule from the fifth minute was worse

## Red checks

- `mutation`: the unpinned sites above, all on the write door's lines. The cheaper detector exists and ran here: `tests/mutation_table.py` against the joined base of this branch counts no site this change adds. It goes green when the write door's pins are on main.

## Forward-carry

- After `on_level`, `min_electrical_power` is the held level; code that means the pump's own lowest reads `thermal_model.band_floor_kw`. Carry: R13-CAPS-AND-FLOORS
- After R13-SOLVE-INPUTS `run_level` reads the limits of the record, not `quiet.caps`. Carry: R13-SOLVE-INPUTS
- The later of this change and the rewrite around `_realize_joint` merges `optimizer.py`. Carry: R13-SEAM-SOLVE-RECORD

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
