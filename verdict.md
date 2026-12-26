Fix review: blocked 992a9923286198fcdd7785510611c6448e82e45e setup-worse: houses that lose heat fast are worse than the pump alone on a day 2 K colder than forecast, matrix row 21 misses hot water on a right forecast too, and part 0 makes matrix row 60 dearer on a healthy computer
pending-ci: gate

First review round. Read: the diff 4a44a6f34277..992a9923 (production code, harness, tests by name), the design 93784b8e and its verdict. Harness: the branch's own `dev/audit/harnesses/r12_slow_device_cycles.py` (the design's; there is no finder's harness, this is an owner report). Its figures for rows 21, 36 and 52 came back to the last digit. Two small drivers of mine call its `play1`: one sets the house's heat loss, one switches part 0 off (`_HELD_HOURS = 0`). They are the reviewer's instruments and are not committed; both are described well enough below to repeat.
"Number" is the harness's one number (bill, comfort terms, end heat priced); lower is better.

## Blocking

### 1. A day 2 K colder than forecast: fast-losing houses are worse, and the matrix hardly holds any
Minimum budget, half-hour solves, `COLD=2`:

| house | loss, kW/K | number, alone to plan | under the floor, K·h |
|---|---|---|---|
| row 21 | 1.0 | 61.3 to 103.6 (134.8 with prices off by a millionth) | 0 to 0.83 (1.25) |
| row 52 | 1.0 | 107.0 to 199.9 | 0 to 1.65 |
| row 21, loss set to 0.7 | 0.7 | 45.8 to 91.5 | 0 to 0.87 |
| row 52, loss set to 0.7 | 0.7 | 79.3 to 65.8 | 0 to 0.39 |
| row 21, loss set to 0.5 | 0.5 | 34.4 to 34.7 | 0 to 0 |
| row 1 | 1.0 | 43.7 to 27.7 | 0 to 0 |
| rows 36, 52, 72 at 0.5; 13, 21, 39, 72 at 0.3 | | all better | 0 |

- The body's "42 of 43" is a sample. Of the 206 admitted rows 203 have a loss of 0.15 kW/K and three have 1.0 (rows 1, 21, 52). Two of those three fail. No loss between was played, though the form accepts it: the house at 0.7 is a new failure that no row shows. This is a class, not row 21.
- **Shortening is not the cause.** The full solve fails row 21 on the same day as badly: 123.0 against 61.3, 1.23 K·h under the floor. The plan runs along the floor, and each half hour of a forecast 2 K too warm takes the house under it. At 1.0 kW/K over 15 kWh/K that is about 0.1 K a cycle, and row 21 shows 0.83 K·h over 7.5 h; at 0.15 kW/K it is about 0.015 K.
- Required by the ruling of 26 December: these houses are not served by the fallback, by one general physical condition asked once at admission, or the cause is repaired. The measured quantity that fits is what the house loses in one cycle to a forecast error, against its mass. Refusing row 1 with them costs nothing but today's behaviour. The matrix then needs rows between 0.15 and 1.0 kW/K on the colder day. If the plan itself gets a reserve, it is a change for healthy computers too and needs its own no-worse table.

Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

### 2. Row 21, right forecast: hot water is missed beyond the null
| | pump alone | plan at 18750, own prices and three null draws | full solve, own prices and two null draws |
|---|---|---|---|
| row 21, short of what is asked, K | 0.63 | 1.42, 1.42, 1.42, 1.42 | 1.42, 1.42, 1.42 |
| row 36 | 0.63 | 0.70, 0.21, 0.21, 0.21 | 0.70, 0.21, 0.21 |

- **Row 21 is a failed row.** The excess of 0.79 K has no spread at all. It is the same 1.42 K with the loss set to 0.5. In three other plant houses (`SEED` 2, 3, 4) the plan is short by 1.42, 1.48 and 2.03 K against 1.98, 0.00 and 2.22 for the pump alone.
- **Row 36 passes, and nothing is to be built for it.** Its excess of 0.07 K lies inside the null's own spread of 0.49 K; in the null draws and in the three other houses it is never shorter than the pump alone.
- Do the two days of row 21 have one cause? In part. In both the plan keeps no reserve, and in both the full solve does the same. But the hot-water miss does not move with the house's loss, so a condition on the house alone will not settle it; it must also ask what the tank holds against the next draw. A condition on the house's loss would refuse row 21 as it stands and leave the same tank in a house at 0.5 kW/K short by the same 1.42 K. That house is not in the matrix.

Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

### 3. Part 0 changes every healthy install and has no before-and-after table; one row is worse
The body compares shortened plans with the pump alone. Part 0 also runs in every full solve, and departure 1 widened it after the design's own measurement. I found no closed-loop comparison of full solves with and without it in the body. I played eight own-tank rows with hourly full solves, with and without it, then the doubtful ones again with null draws:

| row | solves | number, off to on | hot water short, K·steps |
|---|---|---|---|
| 60 (200 L, summer cool) | half-hour, 4 draws | 16.46 to 16.76, 16.98, 16.98, 16.98 | 0.07 to 0.07 |
| 60 | hourly, 4 draws | 17.23 to 17.63, 17.79, 17.79, 17.75 | 0.07 to 0.07 |
| 31 (50 L) | half-hour, 2 draws | +0.21, +0.00 | 1.89 to 0: bought hot water |
| 60 L tank, two rows | hourly, 1 draw | +1.25, +0.06 | 2.72 and 2.99 to 0: bought hot water |
| 5 | hourly, 4 draws | -0.03 to +0.30 | 0 to 0: inside the null |
| 9, 63, install 37 | hourly, 1 draw | +0.02, +0.02, +0.05 | 0 to 0: no null taken |

Row 60 pays 0.3 to 0.5 more, with one or two more starts, and gets no hot water for it in the plant. With part 0 off its number has no spread. By the no-setup-worse order that blocks. Wanted: the own-tank rows, full solves, part 0 off and on, with a null, and either a cure or part 0 not acting where the row gains nothing.

Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

## Judged and not blocking

- The matrix table otherwise holds in my sample: 21 rows (5 of matrix and installs, 2 extra, 7 crossed, 5 at half power by night, 2 under a flat cap), minimum budget against the pump alone, none worse.
  Carry: dismissed: confirmed by replay
- "388 of 395" from the brief: the body's table gives 392 better, 1 the same and 2 worse of 395 (206 and 189). I could not derive 388. Row 36 passes by finding 2.
  Carry: dismissed: count reconciled as far as possible
- Departures. 2 (cap lowered by the level hot water ships at): sound, one shared projection, and its mutant dies. 3 (pump too small reads the capped day): the same rule on the right input, no new constant; its plays were on an earlier solver, as the body says. 4, 5, 6: sound. 1: finding 3. 7 (section 6 out): price tiles and the fuse adviser stay as on the base, so nothing gets worse by it; `SolveGate.pace` is there for the other group to read.
  Carry: R12-CLASS-CLOSE-PRODUCT
- The notice and README say a shortened plan "keeps your temperatures and hot water". Findings 1 and 2 contradict that until they are settled.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- Mutation proof: the body's seven edits and two more (no `little_to_heat`, no `zones_without_store`) each fail a named check; the unedited block passes 49 of 49. Run on a slice of `tests/features_plan.py` with the checks it calls.
  Carry: dismissed: nothing survived
- The refused house is as today: `pace` gives `refused_weeks_moved=0`, and the budget rule returns none for it.
  Carry: dismissed: confirmed by rerun
- `VERSION`, manifest version and notes heading untouched; the one budget file moves down only; `--claims-only` against the base is ok. `env_drift.py --all` against the base: 57 scenarios, no unclaimed drift, no stale fixture.
  Carry: dismissed: checks are clean
- `tests/structure.py` ends 1 here on head and base alike, for a recorded revision this clone does not hold. No budget row fails.
  Carry: dismissed: clone artefact
- The branch does not merge with main. Most conflicts are the base's own; this branch adds `coordinator.py`, `sensor.py`, `solve_gate.py`, `tests/entities.py` and the `coord_*` fixtures, as the body says.
  Carry: dismissed: named in the body for the join

## Not checked
`tests/entities.py` (not finished by the fixer, over 4 GB on the base too) is left to the gate. The whole gate, the architecture score and the 130 unpinned sites were not run. The red history was not read here. Row 52 and the set losses were played once each, without null draws, as was the colder day for every row but 21.
