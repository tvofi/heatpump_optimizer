Design review: revise 6181de5eab15831c6f93bd7b4a315bcf1a345a35: the coil, the charge share, the migration's reach and the store status are right now, but the share's heat goes into the wood tank on 37 of the 194 active installs, a mixed store with a wood tank misses 4.23 kWh of hot water after the update against none today, and the 6 K store loses hot water without a cause (class-open)

Read: revision 3 against 64246a40 and the earlier verdict; the spike's code; `proto/r3/`; ciproxy/job-d12-preheat-own-settings c7917146; ciproxy/job-layered-text-e404079a; design/r12-owner-emitter-conductance b6f41676. Production paths are under `custom_components/heatpump_optimizer/`.
Run here, beyond a design review's duty because the matrix had no such row: `ev/buffer_heat_path.py`, `ev/setpoint_readers.py`, `ev/recount.py` with their output, and four closed-loop lives in the note's second plant (`ev/closed_loop.txt`; install rows from d12_no_worse 91d79c7303).

## The earlier points

| Point | State |
|---|---|
| 1 coil law | Resolved. The orchestrator's run is final: c7917146, 48 of 48 lives, its table equal to the note's to the last digit. Preheat by the volumes costs 10 to 15 % more and misses more hot water on all six rows. The figures are no longer provisional, and the design plans no preheat |
| 2 frozen preheat | Resolved, it is gone |
| 3 migration's reach | Resolved: the model's own predicate, 194 of 514 |
| 4 small stores | Resolved: `buffer_is_store` counts the physical litres |
| 5 station | Resolved: 0.75 above, 0 below, own rows |
| 6 worse cells | Partly: installs 105, 719, 837 and "no diverter" are cured. The 6 K store is a new worse cell (point 2) |
| 7 matrix | Partly: present, but one supported combination is served wrongly (point 1) |
| 8 4-way valve, sibling | Resolved in section 9: bottoms only, and `one_store` is the key for the sibling's stay |
| N1 to N6 | N2, N4, N5, N6 answered. N1 and N3 stay owed, below |

## Revise

1. **The heat a charge leaves below goes into the wood tank.** (`class-open`; note section 11 "For the fixer to solve"; `optimizer.py` `_with_dhw_power`, `thermal_model.py:4143`, `zone_physics.py:395`.)
   - The spike books that heat as `external_heat_kw`. Where a wood tank is modelled, `zone_physics.py` takes external heat out of the buffer and gives it to the wood tank.
   - Counted on the 194 active installs with share 0.7: on 37 the lower zone gains 0.00 of 1.17 kWh and the wood tank warms 2 K. So the plan sees the heat in the wrong tank.
   - This is a supported combination (no clear difference, wood boiler with its own tank). The owner's order blocks it. Which path the heat takes is the design's shape, not a detail for the fixer.
   - The second plant's setups `wood` and `wood4` cannot show it: their rows say `"wood": false`, so no wood tank is modelled.
   - Fix wanted: name the owner and path of this heat, as a quantity of its own beside the pump's space heat and not as external heat, in the one-zone, two-zone and batch walks alike. Then closed-loop rows with share 0.7 on installs whose wood tank is modelled.
   Carry: R12-OWNER-COMBI-LAYERED

2. **The 6 K store misses hot water that today's option does not, and the note gives no cause.** (`class-open`; section 5.)
   - 0.32 of 13.3 kWh with "layered", 0.17 with "no clear difference", 0.00 today; lowest tap 36.3 °C. Most of it falls at the starts 6 and 18 (0.12 and 0.16).
   - For the fully mixed store the note splits the miss by hour and finds it all in the first 12. The 6 K store has no such split.
   - The hand-made two tanks missing 0.29 is no defence: the comparison is with today.
   - Fix wanted: the split by hour, and one row with a share between 0 and 0.7. If a miss after the first 12 hours stays, either a cure or tvofi's ruling on this cell, quoted in the note.
   Carry: R12-OWNER-COMBI-LAYERED

3. **The update itself makes a mixed store with a wood tank much worse.** (`class-open`; section 13 item 1.)
   - Every active store becomes `layered` or `tank_in_tank` with share 0. Install 363 (4-way, two zones, wood tank) on a mixed store, 24 h, planned every two hours: 4.23 of 10.4 kWh missed after the update, 0.00 today. With share 0.7 it is 0.14, still on the wrong path of point 1. The note quotes 1.2 of 6.5 as the worst case.
   - The other default is not free either. Section 8 prices it at 6 %, on the 21 K house. The one-pair store with family taps costs 162.8 with share 0.7 against 122.7 as layered and 141.4 today (it misses less, 2.88 against 3.31). That row is in `proto/r3/results.txt` and not in the note.
   - Fix wanted: both defaults in one table, over the same stores and with the wood row, so that the ruling below rests on them.
   - **decision: owner**: which answer an existing store gets until its owner has answered. Under the order of 25 December neither default passes on every row. My recommendation: keep "layered" only if the update also asks the question visibly (a repair notice, not only a release line) and tvofi accepts the mixed-store rows by name; otherwise share 0.7 until answered.
   Carry: R12-OWNER-COMBI-LAYERED

This was the third note. Under the contract the designer re-cuts to the smallest shape a fixer can start from. Nothing above asks for a new shape: points 1 to 3 are one heat path, a few rows and one ruling. A smaller cut that still replaces the old code is not to be had by leaving out "no clear difference", because mixed stores would then lose hot water.

## Decisions to route

- **decision: owner.** The default until answered (point 3).
- **decision: owner.** Three further cells slightly worse than today: fully mixed, 0.78 against 0.70 kWh, all in the first 12 hours; tank in tank with stirred water, 4 % dearer and 0.10 kWh; rooms piped to the top with family taps, 4 % dearer with less hot water missed. I read them as acceptable, but the order leaves that to tvofi.
- **decision: owner.** Tank in tank keeps share 0 until a real tank's readings are seen. Agreed: with share 0 its worst row is the stirred one above.
- **decision: orchestrator.** Coverage in an independent plant is 45 of the 194 active installs, on a layered store. The other rows are judged on the two trees' own models. A run of all 194 belongs before the merge, not before the fixer.

## On the orchestrator's reading of section 10

1. The three installs: cured by the coil split, 0.00 missed, and the pump's limit is now in the set-point.
2. Tank in tank ships: agreed.
3. The old solver goes: agreed. Share 0.7 brings mixed stores back to about today's hot water, once point 1 is fixed.
4. Part 0 after D2: agreed. Part 1 lists D2's combi code by name.
5. The extra cost over hand-made tanks is now 3 % and buys no measured hot water on the two layered houses. In the second plant the 4 K margin does buy it (0.23 to 0.01 kWh). Accepted.
6. Group piped to the top: run. Bankaifan's 863 rows: see N1.
7. The picture in the redraw group: agreed.

**Bankaifan's house.** `combi_store` is absent there, so neither the migration nor the new law touches it, and 677 of 677 rows without a combi store are byte-identical. It stays as today.

## Notes for the fixer

- N1. The table of the 863 rows is not on origin. The orchestrator links it in the group's brief before part 0 merges.
  Carry: R12-OWNER-COMBI-LAYERED
- N2. Several readers still take the user's raw set-point where the tank now runs hotter. `dhw_planner.py:894` caps the ready temperature with it: on a coil store at 45/40 the cap is 45.0 and the floor 45.3; on a station 45.0 and 50.0, so the extra heat for a window's draw is lost. One life with the cap moved showed no change (0.00 kWh missed both ways), so it does not block. `optimizer.py:5811` prices the reference house's end with it, and `pump_arbiter.py:1644` judges demand by it. Go through every reader of `dhw_setpoint` and write down which of the two it means.
  Carry: R12-OWNER-COMBI-LAYERED
- N3. `dhw_cycle_temp` also reads the raw set-point. Coil store, asked 55, minimum 50, disinfection 60: everyday 61.8 °C, cycle and hard maximum 60 °C. A cycle would then lower the tank, which its own text rules out.
  Carry: R12-OWNER-COMBI-LAYERED
- N4. At effectiveness 1.0 the store's and the pump's limits do not cap the set-point. The refusal covers the form, not a migrated entry. Cap it whenever `one_store` is set.
  Carry: R12-OWNER-COMBI-LAYERED
- N5. A new user who answers "layered" gets two volume fields for one tank. Revision 2 had a help text ("half each if you do not know"); revision 3 lost it. Say it again, with the case of somebody entering the whole tank as the buffer.
  Carry: R12-OWNER-COMBI-LAYERED
- N6. Section 6 leaves out two counts of its own table. Starts rise on 160 of 245 rows (median 2.5, most 5; main's own spread: median 1, most 5), while in the 38 closed-loop installs they fall from 361 to 317. And on the spike's own model "water" is worse on 169 rows, median 0.16 K·h on the installs, inside the spread. State both.
  Carry: R12-OWNER-COMBI-LAYERED
- N7. Section 6 says three closed-loop rows are dearer, all with warmer rooms. Seven are: 339 by 1.18, 19 and 179 by 0.77, 87, 247 and 407 by 0.45, 99 by 0.06. The last four have no cold rooms in either plan.
  Carry: R12-OWNER-COMBI-LAYERED
- N8. No D12 combi row carries an effectiveness, so stations and tanks in tank were played at 0.85, not at 0.75 and 0.95. Set the type's own when all 194 are run.
  Carry: R12-OWNER-COMBI-LAYERED
- N9. The figure "layered, share 0.5: 0.00" in section 4 has no row in `proto/r3/runs/plant.jsonl`. Add the row or drop the figure.
  Carry: R12-OWNER-COMBI-LAYERED
- N10. Solve time on the 245 rows rises from 789 to 1,362 s. Measure it on a quiet machine against the small-computer target.
  Carry: R12-OWNER-COMBI-LAYERED
- N11. Pictures in light and dark, desktop and mobile, per kind, with and without wood: before part 2 ships.
  Carry: R12-OWNER-COMBI-LAYERED
- N12. The emitter design's stay "Combi store" must read `one_store` once part 0 lands, in whichever of the two merges second.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Second-round text in the brief

The paragraph on 07e77e49 and the r12-owner-circulation-planning verdict is about another group and was not judged here.

Seat tokens: not reported by the harness.
