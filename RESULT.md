COMPLETE: the test plant was wrong, not the plan. Repaired, the four combi houses miss 0 h; all whole runs green. Hot water is no reason to hold the combi houses back.

# brc-combi-outcomes

Code: `handoff-wip/r12-brc-combi-outcomes` at 7dbfc074299cedce187a91e4c043f8d72f152aa4, one commit on a924c3d201. Tests only: `tests/house_plant.py`, `tests/setup_outcomes.py`. No pull request.
`handoff-wip/r12-brc-on-m2-final` now stands at f9ac98bb04, which does not descend from a924c3d201. **Cherry-pick this commit there; do not merge the branch** (a merge refuses on claimed_drift.txt). Both files and the production code are the same at both heads, and the pick applies cleanly (tried, not pushed, not run there).

## Answer

**The test plant was wrong, not the plan. No production line changes.** With the plant repaired, the four combi houses miss 0 h, and a hot-water charge left out turns each of them red.

## 1. Where they part

internal_coil, 15 January, tap temperature (`ev/runs/compare_*.txt`):

| step | plan | engine review's store | old test plant | repaired |
|---|---|---|---|---|
| 0, 07:00 | 59.5 | 59.7 | 56.2 | 59.7 |
| 1, 07:15 | 58.1 | 58.3 | 50.7 | 58.5 |
| 3, 07:45 | 55.2 | 55.7 | 37.7 | 56.1 |
| 5, 08:15 | 54.0 | 54.5 | 26.8 | 55.0 |

- First step where they part: step 0, in all four houses. The old plant feeds the rooms' circuit out of the hot part. All its missed hours lie before 09:00.
- What the old plant had wrong:
  1. Volume: 500 l; the product reads 200 + 500 (`dhw_tank_volume` + `buffer_tank_volume`).
  2. Rooms: drew from the hot part. The product keeps that for the taps.
  3. Taps and every charge: went to the bottom half.
  4. Start: read the lower part's temperature as the mean of both, so 26 C in place of 48.
  5. Threshold: 45 C in the store, exchanger left out. At 0.85 the tap needs 51.2 C there. This one was too mild.
- The review's store was sized to this setup and given the plan's own balance in the lower part; only the hot part is compared.

**The four houses at v11.3.5**, old setup (`dhw_combi_tank_enabled`), that version's plan on the repaired plant with the migrated setup:

| house | its own check then | tap under 45 C by its own plan | repaired plant, seed 1 | seeds 1 to 20 | head, migrated setup, 20 seeds |
|---|---|---|---|---|---|
| internal_coil | 0 | 1.50 h | 0.05 h | 4 miss, worst 0.10 h | 0 |
| tank_in_tank | 0 | 0.50 h | 0 | 0 | 0 |
| hybrid | 0 | 1.50 h | 0 | 0 | 0 |
| external_station | 0 | 2.50 h | 0.28 h | 11 miss, worst 0.52 h | 0 |

The third column holds that plan's one store temperature against 45 C at the tap. Its zeros then came from the old plant and the mild threshold.

## 2. The repair

- Litres, split of a charge, exchanger, tap minimum, the pump's hot-water set point and the probe's place all come from `ThermalParameters` and `tank_memory.store_probes`. No second formula.
- **The repair alone was green but blind.** With every hot-water charge taken out, three of four houses still read 0 h: a replay never plans anew, the milder test house left room heat over, and the lower part rose to 90 C and heated the taps. The replay now holds the lower part at the plan's own temperature.
- Threshold: not loosened. It is now the setup's own tap minimum behind the exchanger; all four houses have 45 C.

Charges left out of the plan, missed hours (`ev/runs/faults.txt`; before the hold: `faults_without_stop.txt`):

| house | whole plan | evening charge left out | all left out | smaller ones left out (0.15 to 0.96 kWh) |
|---|---|---|---|---|
| internal_coil | 0 | 2.93 | 3.93 | 0 |
| tank_in_tank | 0 | 2.07 | 3.07 | 0 |
| hybrid | 0 | 2.93 | 3.93 | 0 |
| external_station | 0 | 2.25 | 5.20 | 0 |

- **Limit: a single small charge left out is not seen.** The shared plant's household draws 5.2 to 6.9 kWh a day where the plan reckons with 7.8, and its pump gives 2.54 kWh per kWh at 52 C where the plan reckons with 1.54. That holds for every house of the test, not only these; not changed here.
  Carry: r12-cloud-brc-hotwater
- So the plans were also driven with the plan's own draw and pump (`ev/runs/strict.txt`): 0 h in all eight (the four fixtures and the four migrated setups), coldest tap 45.7 C. With 15 % more draw than planned they miss 0.5 to 3.7 h, never colder than 43.2 C.
- Pins: five new arms in the plant's self-test, one in setup_outcomes (a charge left out is red, also with the pump heating the rooms at full power).

## 3. Production

Unchanged, so the 18 scenarios were not run.

**Seen on the way, for the owner of the batch:** the three combi houses without a second source are planned cooler than in v11.3.5: coldest 18.7 C against 19.8 to 20.0, about 9 h under 19 C, overnight. Same setup with separate tanks: 18.7 C in v11.3.5 and at the head. So combi rooms are now planned like any other house's, inside the limits (19 C by day, 18.5 at night), for 92 kWh of room heating against 133 to 154. People with a combi store will notice it. (`ev/runs/rooms.txt`)
Carry: r12-cloud-brc-hotwater

## 4. Whole runs

| script | before (a924c3d201) | after (7dbfc07429) |
|---|---|---|
| tests/setup_outcomes.py --self-test | rc 1, 2 of 87 arms fail | rc 0, 88 arms pass |
| tests/setup_outcomes.py --curated-only | rc 1, 4 of 30 houses fail | rc 0, 0 of 30 fail, 6 refused as they should be |
| tests/guard_pins.py | rc 0, 1161 pass | rc 0, 1161 pass |
| tests/features_dhw.py | rc 0, 217 pass | rc 0, 217 pass |
| tests/features_model.py | rc 0, 1192 pass | rc 0, 1192 pass |
| tests/house_plant.py --self-test | 9 arms | 14 arms pass |

Also after: comment_ratchet OK, closure.py canonical OK.

- The hybrid house reads 0.9 h before, not the 0.87 h of the find. The other three agree.
- Not run: the full gate, prepr.sh, the body lint (no pull request), the four houses on f9ac98bb04.
- `ev/` holds the scripts (`capture.py`, `compare.py`, `faults.py`, `seeds.py`, `strict.py`, `rooms.py`) and their output in `ev/runs/`. `ev/old_plant.py` is the plant at a924c3d201; `ev/review/store.py` is the engine review's.
