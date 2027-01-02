INCOMPLETE: the design was not frozen at 01:46Z. Read whole at `27e9a17063cd0b589af861e0c6ce280f1bd89a87` of `design/r13-all-well-wip`; as it stands there the answer would be `revise`, class `product-tradeoff-regression` (13, 2, 1, 8, 9, 6).

## Findings, heaviest first (numbers as in FOUND.md, which has every change and test)

- **13. Two common healthy houses read "Something needs a look." for good.** Who: (a) hot water, disinfection on (the default) and no tank sensor, by a comment in the code most installs: `dhw_legionella_unverified` stands from the first cycle on; (b) an owner who set the hot water to 50 C in place of the stock 55 C: `dhw_legionella_above_setpoint` stands as long as the pair does. The table names neither, so both read `look`; the 120 healthy cases and the healthy year of the replay are given no notice but the cold ones, so neither "0 of 120" nor "0 of 26,280 days" can show it. Should: no word for either, as for `cold_unwatched`. Run on production `running_cycle.judge`, `legionella_notices.ceiling` and the designed `line`.
- **2. A dead pump and 12 C read "All is well."** Who: a house whose Off windows leave the cold watch no open stretch (2 h in 6, 1 h in 4). The alarm stood 0 of 672 half hours in 14 days. `cold_gap` answers `cold_unwatched_windows`; the sketch asks only for `cold_unwatched`. Should: the calm row whenever `cold_gap` is not None. Run on production `cold_watch.step`, `off_now`, `cold_gap` and the designed `line`.
- **1. Ignore cannot end a red line.** Who: a reversible pump with a supply switch that cools on purpose (90 of 90 summer days end with the notice up); a replaced disinfection switch, for good. Ignored, the line still says "Something needs you now.". Should: Ignore silences every notice, only `too_cold` stays over it. Run on production `note_cooling` and the designed `facts` and `line`.
- **8. Combi tank: "Hot water ready: now" at 40.6 C in the tap**, 3 h early. The figure compares the store with the degrees at the tap. Should: ask `store_temp_for_tap`. Run on production `ThermalParameters`.
- **9. A solar house reads amber every night**, and a house whose COP sensor is `unknown` at rest whenever the pump rests. Should: `InputHealth` holds those two quiet. Run on production `InputReader`.
- **6. Commit 3 is a new alarm, not the line.** No finding names it, it reverses the approved message path ("a room closed by choice is no fault"), it reaches the phone, and it breaks the null control of the note ("the sensor only reads"). Should: its own proposal; the three unseen faults stay under Limits. By reading.
- **3. "The room temperature is not measured" to an owner who listed room sensors** on two floors. Should: one sentence true of every cause, e.g. "No fault seen. A cold house would not be noticed.", with `cold_gap` as the one owner. Run on production `cold_gap`.
- **4. Raw words `update` and `room` on the card**, in all six languages; after a failed update no reading is missing. By reading the card at `4fca91e5d5`.
- **10. The payment moves code that R13-INPUT-RANKING deletes later**, under another name and place than its note knows. Should: an item to that group, or a payment that stays. By reading both notes, the sketch and the order in `HOT-FILES.md`.
- **5. "A voice assistant says the same words" is not so**: the intent answers with the raw state, "too_cold". By reading the sources of Home Assistant 2026.12 and its intents (en, sv, de).
- **Small: 7** (`stat_kind` breaks a pinned family of four; `because` must carry the key of the text), **11** (nobody owes the rows of a pause and a safe stop), **12** (two sentences of the note, one Swedish text that reads as an order, `issues.described` in no commit).

## Followed and found right

- One place decides the line and one the sentence, as ADR-R13-011 asks; the score moves to the Health page; a failed or late update reads `cannot_see`, never `well`.
- The owners exist and are asked, not copied: `has_plan`, `plan_stale_limit_minutes`, `measured_beside_floor`, `house_loss_converged`, `probe_install`, `weather_forecast_stale_hours`.
- The id rule gives the sensor an id that the card finds by its suffix. The `issues` texts can load beside `exceptions`.
- Comfort and Boost never read `no_plan`. A tank of its own gives the right hot-water figure. A solar meter that rests at 0 W reads well.

## Not read, not run

- Run again by me at this head: `test_line.py` (41 rules, 44 mutants, none alive) and `kinds.py` (0 of 120, 0 of 5,184), as the note says. Not run: `replay.py`, `sooner.py`, `preview.mjs`; the year table and the picture measures are taken as written.
- Not tried: a real Home Assistant, a phone, a real voice assistant.

Left: once the design is frozen, read what changed after 27e9a17063cd against 13, 2, 1, 8, 9 and 6 first, then the rest, and give the verdict.
