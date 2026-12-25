Design review: revise fe38e2ad21a94c8134f31d64b281c64261c9a6d5 class-open: a power cap under the pump's lowest level makes Off steps that the quiet-hours refusal does not see, and there admitted houses with their own tank get less hot water than from the pump alone

Measured at the note's base 6664c6cbdda3 with `spike.patch` and `cure.patch`, in the note's own plant (`proto/cycles.py`, `loop.py` at 853350e6, rows at 48ec9c61), a solve every half hour. Control: four stored rows of `half_rows.jsonl`, both arms, come back to the last digit. **One point is left, and its cure is one more line in `refusal()`.** Everything else in the note may stand as it is.

## The four points of the verdict on a951c0ef

| point | state now |
|---|---|
| 1, extras played on the default house | **Resolved.** `readable()` unwraps the config and stops on one it cannot read. Recounted here: 206 admitted, 979 refused, 51 bare tables, each reason as the note gives it |
| 2, admitted houses worse than today | **Resolved for the inputs the note plays**: see "Checked" below. Open for power caps: point 1 below |
| 3, a refused house got fewer full plans | **Resolved.** `budget()` returns no budget under a refusal; `pace.py` rerun gives the stored table byte for byte, with its assertion that a refused week equals today's |
| 4, hot water with colder weather than forecast | **Resolved.** The figure is stated, and own-tank rows were played in the closed loop with the error |

## Revise point

1. **class-open. Low power caps are a sibling of quiet hours, and are neither refused nor played against the pump alone** (design.md section 4, "quiet hours | any Off step (`off_steps`)"; section 5, the fuse cap row, which compares with the full plan only).
   - The solver widens the Off mask itself: `off_under_floor(limits.off_steps, power_caps_extra, ...)` (`optimizer.py:4623`, `runs.py:124`) turns every step whose cap is under the pump's lowest level into an Off step, on an install that holds its levels to that floor. On the others the step stays capped to almost nothing. `refusal()` reads `off_steps` alone.
   - Such a cap is a supported setup: the fuse guard gives `clip(fuse - house load, 0, ...)` (`coordinator.py:5583`), with no lower limit but 0, and a cap the pump cannot meet follows from a high house load.
   - Played: day "winter typical, winter cold", budget 18750, on the admitted houses of the note's own cross. Hot water short, in K-steps under `_dhw_requirement`, the note's own measure:

   | cap | houses with own tank | short plan | pump alone | pump alone, held to the same cap |
   |---|---|---|---|---|
   | 0.5 kW, 22 to 06 | 3 of 3 worse | 6.01 | 2.45 | 1.86 |
   | the same, second house seed | 2 of 2 worse | 6.01 | not played | 1.51 |
   | 0.1 kW, 17 to 21, eight houses | 8 of 8 worse | 8.73 | 2.45 | 16.67 |
   | the same, `5 d12-installs F - wood` | worse | 39.98 | 2.68 | 52.22 |

   - In the evening rows the tank also spends 1.7 K h (8.6 in the last row) under 45 C in the draw hours, against 0 for the pump alone. A pump held to the cap does worse there, so those rows turn on the baseline; the night rows are worse against either one.
   - The full plan falls short by the same 6.01 in both night rows it was played on. So this is the plan and not the budget, as with the four-way valve, and the same answer fits.
   - The one number is better in all 14 capped rows (for example 47.57 against 64.18). It does not decide: the note lets hot water stand alone.
   - Limits: the caps were given as windows, while the fuse guard's own cap is flat over the horizon; that shape was not played.
   - Fix wanted: refuse by name when any step's cap is under the pump's lowest level (read the mask the solver uses, or the cap itself where levels are not held to the floor), add it to the table of section 4 and to the test list, and correct the fuse row of section 5. Nothing need be replayed for a refusal: such a house then stays as today.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

This was the third note. By the contract the designer now cuts to the minimal shape a fixer can start from; with the refusal line above added, this note is that shape.

## Notes for the fixer

- Silent windows (`quiet_silent_windows`, `silent_mode_windows`) are not named in the matrix of section 5. Played here at half power from 22 to 06 on ten admitted houses of the cross, none is worse. Add the row and keep one as a test.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- `proto/tables.py` stops with a TypeError on `rows.json` as `loop.sh` calls it: `config()` does not skip the 51 bare tables. The table for the 206 rows can therefore not be made with the stated command. Skip rows whose third field is no mapping before the harness goes to `dev/audit/harnesses/`.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- A house can become refused while a shortened plan is in force (new prices, a first quiet window). Say in the code and test what happens to that plan; today's rule lets it stand until `plan_stale_limit_minutes`.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

## Checked and in order

- Perturbations the note does not have, short plan against pump alone, over admitted rows drawn evenly from its seven classes: weather 2 K **warmer** than every forecast 26 of 26 better; a second house seed 20 of 20 better; the untested gap of the 5 kWh line (own-tank rows with the household's use lowered until the measure reads 5.3) 11 of 11 better.
- The space heating pinned off from 22 to 06 on ten admitted houses, winter cold: 10 of 10 better. The safety loop releases such a pin, so it is no sibling of quiet hours. Heating or hot water blocked by the pump's own mode is none either, by reading: the block is set when the pump's observed mode does not make that heat.
- The quiet-hours refusal: replayed, 106.4003 against 60.172, the +46.23 of the note.
- The crossed table recomputed from the stored plays: 161 admitted, 160 better, 1 the same, 0 worse; two zones without a store, quiet hours and nothing to heat each hold a worse row there.
- Four-way valve: that layout is reached only as `two_tank_4way`, also where no layout is chosen, so the test catches it.
- Horizon: always 24 h at 15 min, so no longer day can halve the work per step.
- Seam: `work.py` does not exist at the base; of the 45 open `design/*` refs none claims the budget, `SolveLimits` or `admit_background`. The sibling list of section 9 matches a search of the package.
- Size: three parts, each its own pull request; part 1 is the group's M.
- `decision: owner`, `decision: orchestrator`: none open.
- Not done: product suites, budget 75000 under a cap, the flat fuse cap, and caps on other days than "winter typical, winter cold".
- Token count: not reported by this harness.
