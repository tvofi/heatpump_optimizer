Design review: revise 64246a40c73fd41f6ff5c46929e5581178b2d434: right owner and right shape (two ordinary tanks replace the one node), but the coil law is contradicted by the measurement and sets what the pump is told, 320 of 514 D12 combi installs are changed without a row, five measured cells get worse, and the combination matrix is missing (class-open, architecture-unsound, harness)

Read: the note and its `proto/` at 64246a40c7; the tree at ab7f45c2ad; ciproxy/job-d12-layered-e404079a and job-d12-layered2-e404079a (e689245922); d12_no_worse at 91d79c7303; design/r12-owner-emitter-conductance b6f41676; handoff-wip/r12-d-combi-repairs. Production files are under `custom_components/heatpump_optimizer/`. No closed loop was run here. One count was made: the note's migration applied to the 514 combi installs (`ev/migration.py`, `ev/migration.txt`).
The combination cells below are supported setups, so each worse or missing one blocks under the owner order of 25 December.

## What holds

- Seam: the physical model owns the store, and the readers only call it. No second owner.
- Shape: it replaces today's combi code (part 1 deletes the node, its flux rounds and its two transforms). On layered stores it takes rooms from 35.1 and 45.8 K·h under the minimum to 0.1 and 0.0.
- The live install: `combi_store` is absent there, so neither the migration nor `coil_shares` touches it. `proto/r2/equal.py` shows bit-equal 24 h plans on two climates. That is equality with today, not a measured closed loop on its own store: the 863 rows are still owed (N1).

## Revise

1. **The coil law is wrong in size, and it decides what is written to the pump.** (`architecture-unsound`; note sections 1 and 7, `coil_shares`, `dhw_tank_setpoint`.)
   - With 0.85 and equal halves the law gives the lower zone about 40 % of a draw. The live export gave about 6 % in the 12 fast draws. The size is uncertain, the direction is not.
   - The law therefore also makes the upper coil too weak (0.61) and asks for too hot a top. For 45 °C at the tap with 27 °C below and mains at 10 °C it wants 60.5 °C. A lower coil that gives 6 % leaves 0.83 above and wants 51.7 °C.
   - On the D12 rows active today (user's set-point 55 °C) the write to the pump goes from 55 °C to 70 °C on 146 of 194 and to 60-66 °C on the other 48. That is a lower COP, or an electric heater, for an unmeasured constant.
   - **Answer to the preheat question: a layered store may not count on preheat by default.** Lower share 0 until learned or measured, and the split of the coil a stored quantity of its own, not derived from the volumes.
   - Do not take the note's arm "whole coil to the upper zone" as already refuted. It lost (4.2 of 6.5 kWh of taps under 39 °C) in a plant that obeys the same series law the plan uses. `proto/layered.py` shares the plan's formula, so it cannot test it. Repeat it at a plant share of 6, 20 and 41 %.
   - Fix wanted: that three-point closed-loop row in the note (harness: handoff-wip/r12-d12-preheat-64246a40), the default chosen from it, and the set-point written to the pump shown per row. No result ref for that row existed when this verdict was written.
   Carry: R12-OWNER-COMBI-LAYERED

2. **Preheat is frozen for the whole plan.** (`architecture-unsound`; section 1, `dhw_feed_temp` in `coordinator.py`.) The mains temperature is resolved once per solve from the lower zone's temperature now. The solver lets that zone fall and still counts its preheat for 24 h, and warming it earns no hot water in the objective. So the last bullet of section 5 ("telling the plan the pump's highest temperature, so that it would warm the lower zone instead") cannot work in this shape. With lower share 0 (point 1) this fault goes too. If preheat is kept, it has to follow the planned lower temperature.
   Carry: R12-OWNER-COMBI-LAYERED

3. **The migration changes houses that are not planned as combi stores today.** (`class-open`; section 1 `__init__.py`, section 2 "Migration".) `combi_tank_active` (`thermal_model.py:319`) needs a throttling valve, 100 L and no wood coil. The note's migration reads only the flag.
   - Of the 514 D12 combi installs, 320 are not active today. They run a separate 300 L hot-water tank, and the migration overwrites it with 25 to 225 L. The note names no such case and claims settings "are carried over".
   - Only 6 of the 15 sampled installs of section 5 are active today, so "today" in that sum is mostly not the combi option.
   - Fix wanted: migrate on the model's own predicate and leave the others as they are, or show each of them no worse.
   Carry: R12-OWNER-COMBI-LAYERED

4. **Halving a small store takes away its store status.** (`class-open`; section 2, "needs neither a throttling valve nor 100 L".) `buffer_is_store` needs 100 L in the buffer. A combi store of up to about 170 L with a 30 L coil is a store today and has under 100 L in its lower zone afterwards, so the end-of-day credit and the store limits stop applying (`optimizer.py:3939`, `:4045`, `:4945`, `:5025`, `:6174`). Two D12 rows show it: 936 and 973 (130 L today, 65 L after). Fix wanted: the predicate judged on the physical store, and a row at 100 to 200 L.
   Carry: R12-OWNER-COMBI-LAYERED

5. **The fresh-water station is a supported type and is not in the note.** (`class-open`; `const.py` `COMBI_TANK_PRESETS`, 128 of the 514 rows.) It takes water from the top and returns it to the bottom, so there is no coil in the lower zone. The migration makes it `layered` and gives it a lower coil of 0.5 and an upper one of 0.5; the write goes to 70 °C. Right values are 0.75 above and 0 below, plus the cold return into the lower zone. The acceptance plant already has the kind (`d12_layered/plant.py`, "station"). Fix wanted: its own share, its own closed-loop row.
   Carry: R12-OWNER-COMBI-LAYERED

6. **Five measured cells get worse, and the matrix has no per-row comparison.** (`harness`; section 5, owner order of 25 December.) Missed hot water, today to split: 105 0.00 to 0.04, 719 0.00 to 0.31, 837 0.00 to 0.10, no diverter 0.41 to 0.67, fully mixed 0.08 to 0.21 kWh. The rest is given as sums over 15 of 514 installs, which hide worse rows. `d12_no_worse` with `combi.json` (580 rows) is not mentioned. Fix wanted: its table, per row, beyond its own noise, plus closed-loop rows for the listed ones; and `other.json` byte-identical as the null.
   Carry: R12-OWNER-COMBI-LAYERED

7. **There is no combination matrix.** (`class-open`; `designer.md` step 5.) Section 2 is a list of cases. The words station, wood coil and 4-way do not occur in the note; radiators are "not run"; cooling, two probes across the installs and one or several circuits have no row. Fix wanted: a table from the forms (three store answers and four old types; layout and valve; zones and emitters; wood tank, wood coil, solar; diverter; one, two or no probes; on/off and modulating pump; set-point entity or none; cooling), with a test per row or the reason it stays as today.
   Carry: R12-OWNER-COMBI-LAYERED

8. **The 4-way valve and the return into the store's bottom are missing, and the sibling design loses its key.** (`class-open`; 129 of the 514 rows are `two_tank_4way`.)
   - With a layered store the bottom is the lower zone. The return and the outlet above the set point follow that zone, not the top and not a mean. Say so, and say which layouts have it.
   - design/r12-owner-emitter-conductance holds combi stores out of its learner by "the combi switch" (its table of stays, row "Combi store"). This design deletes that switch. After the migration the stay never fires and the learner takes samples it was meant to refuse. Fix wanted: name `combi_store` as the replacement key, and count draws and hot-water charges as movements of the lower zone.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

## The setup question when the answer is wrong

- Tank in tank: safe in the plant built for it (rooms 0.1 K·h or less, taps whole, unless the water is stirred: 0.26 kWh short with no "today" run beside it). The plant's wall (0.5 kW/K) is the note's own estimate. Ships, with that said in the note.
- "Layered" answered on a mixed store: only hot water is at stake, rooms hold. With one probe all three answers plan the same, so the exposure is the one of the next section.
- "Layered" with two probes on a store that is really mixed has no row. The lower probe then reads warm, which is the case that lost 1.09 of 6.5 kWh ("one reading for both zones"). This is the one wrong answer that may not be safe, and "layered" is the default. Row owed under point 7.

## On the orchestrator's reading of section 10

1. **Three installs not accepted, pump limit in the plan: right verdict, wrong cause.** The limit is already in the plan for every tank: `heat_pump_max_outlet_temp`, applied in `thermal_model.py` (`simulate_dhw_step`, `dhw_cap_per_cop_kw`). It is empty on 512 of 514 rows. The one gap is new code: `dhw_tank_setpoint` caps at the store's maximum and not at `pump_max_outlet_c`; cap it there too. What makes these installs ask for 61 to 63 °C is the coil split of point 1. With the measured direction the need is near 52 °C, under any pump's limit. So rerun them after point 1 before adding a rule. Where the limit is unknown, it can only be learned from a charge that stops.
2. **Tank in tank ships: agreed,** with the row above.
3. **The old solver goes: agreed, but "no clear difference" may not lose hot water against today** (0.05 to 0.14 kWh per 36 h by hand-made two tanks; 0.70 to 0.78 and 0.08 to 0.21 by this design). The money argument also turns: there the hand-made two tanks are 4 to 11 % cheaper than the option, so the 6 % extra is this design's own set-point, not the price of dropping the solver. The cure needs no second solver: the note names one cause for "fully mixed" and "no diverter", that a charge also lifts the lower zone while the plan books all of it on top. Give the charge a share that goes below: 0 with a diverter on a layered store, the lower volume's share on a mixed one or without a diverter. One number, linear, and it cures both cells or shows it does not.
4. **Part 0 after batch D2: agreed.** D2 changes the same functions (`dhw_step_target_c`, `dhw_cycle_temp`, `dhw_store_of`, the flux exchange) and brings its own pump and store limits (`pump_heat_stop_c`, `buffer_store_max_c`). Part 0 makes D2's flux-exchange, cycle-flux and limited-store code dead for migrated houses. It cannot replace them now: it is not approved and D2 also serves the houses until then. What can be done: no further combi rules in D2, and part 1 lists D2's by name for deletion.
5. **5 to 10 % over the hand-made tanks: not justified.** In the acceptance rows the hand-made house misses 0.00 kWh of hot water on both layered stores. Its probe does run under the minimum (117 K·h on the 10 K store), yet no tap falls short. So the better promise buys nothing that was measured, and the extra money comes from the hotter top of point 1. The tap minimum is the right promise once the coil split is right; show the cost again then.
6. **Agreed,** and both are needed before the fixer (N1, N2).
7. **Agreed.** The picture needs light and dark, desktop and mobile per store kind, and only light desktop was rendered (N3).

## Second-round text in the brief

The brief's paragraph on a second round at 07e77e49 with a verdict on r12-owner-circulation-planning is about another group. This note has no earlier verdict; no point of that verdict was judged here.

## Notes for the fixer

- N1. The 863 rows of the live install, played by the seat that holds the file, before the build: one row for two tanks as entered there, one for `layered`.
  Carry: R12-OWNER-COMBI-LAYERED
- N2. One row with a group piped to the top (section 6), before the second requirement counts as met.
  Carry: R12-OWNER-COMBI-LAYERED
- N3. Rendered previews in both themes and both widths for all three kinds, with and without wood, in the redraw group.
  Carry: R12-OWNER-COMBI-LAYERED
- N4. "Two slots naming the same entity" is treated as one probe. For a house without `combi_store` that must stay as today.
  Carry: R12-OWNER-COMBI-LAYERED
- N5. The migration is one way: a downgrade is refused only on the major entry version. State what an older release does with the halved volumes.
  Carry: R12-OWNER-COMBI-LAYERED
- N6. The hot-water learner now runs on migrated stores (`coordinator.py:6052` keeps it off today because the probe also moves with the space side). Give it a row or keep it off.
  Carry: R12-OWNER-COMBI-LAYERED

## Order of work

Point 1 first: it decides points 2 and 5, the three installs, the money of section 10 item 5 and part of the mixed store. Then the charge share, then the matrix run.

Seat tokens: not reported by the harness.
