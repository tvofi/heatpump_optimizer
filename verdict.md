Fix review: blocked ece754ae17f00b46d90f04029485a7a207012a14 row-worse: over three days the stop leaves install 661 with more hot water missed in every draw, and makes matrix row 7 dearer behind a 3-way valve
pending-ci: gate

First fix review of Part 1. Judged: its own diff, `4a44a6f34277cbe03b5208247b718418bf136c6e...ece754ae17f00b46d90f04029485a7a207012a14`. The code does what the approved design says and I found no fault in it. What blocks is the owner's rule that no supported row may get worse. The handoff itself reports three such cases and asks for a ruling. I replayed them and they hold, they reach further than the handoff says, and there is a fourth install.

## Blocking

1. **Rows that get worse over three days.** Harness: `dev/audit/harnesses/r12_circulation_tank_stop.py`, the fixer's, with `d12_no_worse/rows.json` at 80b110546be2e613db59dfa0233fe80ed6cfb04c. Options: `--hours 72 --rules today,stop,today@1,stop@1,today@2,stop@2`. Each install was played from start tanks of 50 and 65 °C, behind a 3-way and a 4-way valve, in three draws.

   Hot water missed, hours in three days, today to stop, by draw:

   | Install | 50 °C, 3-way | 50 °C, 4-way | 65 °C, 3-way | 65 °C, 4-way |
   |---|---|---|---|---|
   | 661 | 1.70 to 1.95; 1.72 to 1.97; 1.72 to 1.97 | 1.47 to 1.62; 1.48 to 1.88; 1.47 to 1.88 | 1.80 to 2.22; 1.82 to 2.23; 1.80 to 2.22 | 1.73 to 1.62; 1.75 to 1.62; 1.75 to 1.62 |
   | 8 | 2.90 to 2.98 in all three | 2.98 to 3.25; 2.55 to 2.82; 2.98 to 3.25 | 3.02 to 3.00 in all three | 3.27 to 2.98; 2.93 to 2.93; 3.27 to 2.98 |
   | 655 | 0.95 to 0.95; 0.87 to 0.87; 0.83 to 0.83 | 0.88 to 0.88; 0.87 to 0.98; 0.83 to 0.97 | 0.92 to 1.15; 0.98 to 0.98; 0.98 to 0.98 | 0.75 to 0.85; 0.93 to 0.98; 0.98 to 1.03 |

   - **Install 661 is the firm one.** It is worse in three of its four cells in every draw, by up to 25 minutes where the handoff says 15. Summed over the four cells it goes from about 6.7 h to 7.4, 7.7 and 7.7 h. Today's own figure moves by at most 0.02 h between draws, so this is not noise.
   - **Install 8** is worse behind both valves from 50 °C, by 5 and 16 minutes. From 65 °C it is level or better. Its 4-way figure for today moves by up to 0.43 h between draws, so only the two 50 °C cells, equal in each paired draw, count.
   - **Install 655 is not in the handoff.** It came from my own sample, chosen by position before any result was seen. It is over the harness's limit in 5 of 12 pairs and never better by more than 0.01 h. Its noise is of the same size, so it supports the finding and does not carry it.
   - **Matrix row 7** rises behind the 3-way valve by 5.9 on 376 from 50 °C, and by 6.7 on 626 from 65 °C, in all three draws. The null control moves it by at most 0.3. The bill is the same; the time over the band costs more. The handoff names only the first. Behind the 4-way valve it is better by 19 and 135, so the sum over its four cells falls.

   The money number of installs 661, 8 and 655 falls, often by a lot. The owner's decision of 25 December says that missed hot water is never bought with money, so that does not settle it.

   **One day is too short to clear a row.** A day's play credits the heat held in the tank at what it costs to make again. In a warm spell that heat meets another warm day, and nothing in the solver knows that the pump stands. The one-day run cannot show either effect, so its 0 worse of 988 does not answer the three-day cases.

   To clear it: land Part 2, which tells the plan that the water stands, together with Part 1; or get tvofi's own ruling that the one-day run decides. In either case play every case where the stop acts for three days; 103 of about 269 have been played by the fixer and 22 more rows, one cell each, by me. A branch for these rows would break the owner's note on special cases, and the fixer was right not to add one.
   Carry: R12-OWNER-CIRCULATION-PLANNING

## Never stopping below 0 °C outdoors

- **Frost safety: sound.** The stop ends at once under 0 °C, and also when the outdoor reading is lost. With no outdoor entity it uses the forecast, and with no forecast row it does not stop. Today's rule keeps its own 0 °C limit beside it. Mutants that drop the limit, or the lost reading, both turn the suite red.
- **Cost: none that I could measure.** I replayed 34 one-day cases with the limit removed from both rules. That is 19 taken by position from the three colder climates (start tank 65 °C) and 15 with a wood furnace (start tank 80 °C). The pump stood no minute longer and no number moved. In freezing weather no room in these plays reached the top of its band, so nothing was there to stop for. A freezing, sunny house with a fire into the buffer was not played.

## What was checked and holds

| Item | Result |
|---|---|
| Mutants | 13 of 13 red in `tests/features_actuation.py`: coldest zone, start at the top, frost limit, lost outdoor reading, fire line, combi store, 30 minute wait, return inside the plan, forgotten stop, write in flight, run at Home Assistant's stop, the stop applied, the fault hold |
| Suites at the head | `features_actuation` 418 and `features_model` 669 checks pass; `structure.py` passes, no row raised |
| Null control | a price moved by a millionth: 12 three-day pairs, all the same, largest rise 0.136 on numbers up to 329000 |
| New three-day sample | 22 rows from the two summer climates, one cell each: 17 act, 7 better, 15 the same, 0 worse on the number, 1 with more hot water missed (655) |
| Combination matrix | 247 of 1116 rows reach the stop, as the handoff says. Every other install goes past `tank_between` to today's answer; combi stores and zone groups are named and stay as today |
| Release of the refusal | the stop ends by itself: any zone at the day's target, the rails, a lost reading, 24 hours. No person is needed |
| Special cases | no branch for a single row. Each constant has a reason from physics, wear or a user setting |
| Protected files | `VERSION`, manifest version, notes, golden files and both claim files are untouched |

## Notes

- Note: body-missing: `handoff-body/r12-owner-circulation-planning` does not exist. I read the body on `handoff-wip/r12-owner-circulation-planning-body`, which the body lint refused: a raised cap in batch D's `tests/features_frozen_budgets.json` without a justification section, a carry file and a carry group that are not in the tree, and an unticked licence box.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: body-figure: the body gives 15 minutes for install 661 and one worse cell for matrix row 7. See the blocking item for what the four cells give.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: harness-duplicate: the harness defines `measured` twice with the same text. One should go.
  Carry: R12-OWNER-CIRCULATION-PLANNING

## Not checked

The full one-day run of 988 pairs, which I did not repeat; the architecture score of +0.0035; `golden`, `env_drift` and `entities`; the mutation table; the red history of the commits, which is not read in a box. The plant is the fixer's harness, not a second one of my own. The freezing variant and the mutant driver are mine and are not committed.

RESULT three-day named cases: 36 pairs, 6 worse on the number, 15 with more hot water missed
RESULT three-day install 655: 12 pairs, 0 worse on the number, 5 with more hot water missed
RESULT three-day new sample: 22 pairs, 0 worse on the number, 1 with more hot water missed
RESULT 0 °C limit removed: 34 cases, 0 changed
RESULT mutants: 13 of 13 red
