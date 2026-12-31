Design review: revise d0a5958696e0cfb90a279c88df2dfa3d998483c7 architecture-unsound, class-open, harness

Note read: `design.md`, `spike/` at d0a5958696e0cfb90a279c88df2dfa3d998483c7. Measured on v12.0.0, d04c3bef186f3f4df0bc8d4eead12773a32b869c. No production code, no pull request.

The page is close. Eight of the ten old points are answered, no false alarm was found in v12, and 28 rows is a fair size. It cannot go to builders yet: three rows can still say Fine with no reading behind it, the known weakness of v12 is not named, and the card has no pictures. The repairs are to four rows, one new part and one test.

"Run" means a script was run on v12 by this seat; "read" means code read at v12, by a helper agent unless said otherwise.

## Revise points

1. **"Does the plan keep the lowest room temperature" says Fine with a dead room sensor.** architecture-unsound. `design.md:120`, `:121`; `spike/page.py:231`. The proof is the plan's own figure, and the figure is written whatever the plan started from (read: `optimizer.py:4841-4851`). Run: the note's house `mode_dhw_only` with `sensor.indoor` unavailable before the solve gives `power_cap_breach_c` 0.0 and "Yes, at every step, though a limit is in force", while `rooms` on the same page says the sensor does not answer. The same with the tank sensor dead as well. `plan_dhw` is built by the same function and has the same gap; that half was not reproduced, since no hot-water block could be brought about in the test houses.
   Why the note's test missed it: `test_page.py` silences every sensor at once, the pump's mode too, so no limit is in force and the figure is absent; and it removes only the keys a row names itself.
   Wanted: `plan_cold` also proved by `!D.reading_ok.upper_floor_temperature` or the room average, `plan_dhw` by `!D.reading_ok.dhw_temperature`. Without it: Cannot tell, "the plan started from a calculated temperature". Test: silence one sensor at a time before the solve, leaving the others live.
   Carry: r13-help-page
2. **Two more rows are Fine when nothing was judged.** architecture-unsound.
   - `setup` (`design.md:119`, `page.py:222`): the proof is the time of the check. v12 runs the check at every start (read: `setup_history.py:342-349`), also with no history. Run: `setup_check.review` with every sensor set up and an empty history gives 22 verdicts, 17 "unchecked", 5 "fits" that only compare settings, and no question. The page then says "found nothing", Fine. The text "has not run since the start. It needs some days of readings" is also out of date. Wanted: the record keeps how many verdicts were judged on history and how many were not; Fine only if at least one was; otherwise "ran at {at}, too little history yet".
   - `learned` (`design.md:117`, `page.py:203`): `drift_alarm` is a plain False also when nothing was ever compared (read: `coordinator.py:987`), so as a proof it is always there. The other proof is a count of 50 samples of something else (read: `fabric_learning.py:137-144`). Run: 50 samples and an untouched drift record give "The house behaves as learned". No published key says the detector has judged. Wanted: publish the number of days it has judged and prove by it, or make the row Shown.
   Rule for the engine: a proof that is a verdict's default value is no proof. A test should hold each proof to a fresh coordinator and find it absent.
   Carry: r13-help-page
3. **The known weakness of v12 is not named.** class-open. `RELEASE_NOTES.md:22` says that combi houses with two zones run short of hot water more often in cold weather, and that a repair is planned. No text of the page says so, nor does any text in the product (read: `strings.json`, `docs/`). Run: a two-zone combi house with the tank at 38 °C and 48 °C needed gives, for "The hot water runs out": `hot_water` Look here, but `plan_dhw` "No limit holds the pump back in this plan", and set-up, notices and sensors Fine. The owner is left to look for a fault of their own. None of the 18 houses has two zones on a combi tank, so the matrix could not show it.
   Wanted: one more part in `hot_water`, for two zones on a combi store with the tank below what the plan needs: "This version runs short of hot water more often in houses like yours in cold weather. A repair is planned." Look here, no new row. Two zones is `D.two_zone_enabled`; the combi store has no key in `coordinator.data`, so `gather` takes it from the settings. The part and its text go when the repair ships, and the note must say which group removes them. Add the house to `houses.py`, layered, uniform and tank-in-tank.
   Carry: r13-help-page
4. **The card tab has no rendered previews.** harness. `design.md:76`, `:94`. The contract (`design-review.md` step 4) asks for pictures of a new card view, light and dark, desktop and phone, before `approve`. The note leaves them to the card step. Wanted: either the pictures, or cut step 5's card tab out into a note of its own; steps 1 to 4 need no picture and could then be approved without it. The second is the shorter way.
   Carry: r13-help-page

## 1. The ten points of the last verdict

The designer's harness was run on v12: all 30 checks ok, the same alarms per house as on d3371c25c8. Its three mutants each fail there too. The last verdict left no harness of its own (`ev/` holds only `HEAD.txt`).

| point | answered | where |
|---|---|---|
| 1 plan keeps the lowest | for a missing figure, yes; not for a missing reading | `design.md:120-121`; point 1 above |
| 2 missing readings shown as fine | `hot_water`, `pump`, `efficiency`, `holds`: yes. Not everywhere | `design.md:18`; points 1 and 2 above |
| 3 pump control off | yes | `run_pump`, `page.py`; run: a house with a power switch is Fine |
| 4 frost hold | yes, and the designer is right that the hold keeps the pump on, not off | run: `frost_hold.gate` gives `[None, True]` on v12 |
| 5 false alarms | yes | section 3 below |
| 6 combi stores | yes; two zones on one is missing | point 3 above |
| 7 cost | yes | `run_pump` is under E |
| 8 device writes, per-room | yes; every named function exists in v12 and no device write is missed | `design.md` section 3; read: all `async_call` and publish sites |
| 9 steps that stand alone | yes | `design.md` section 4 |
| 10 the report | yes | run: seven planted values, none printed |

## 2. The proof taken away from every row

By a script of this seat, over the 18 solved houses and the healthy one, all 11 symptoms, 3270 removals. Judged on the part itself, not on whether it still names the removed key as the designer's test does. Result: no part stays Fine except `sensors`, which stays Fine with a smaller count; see the notes.
That shows the engine works. It does not show that each proof is one, and three are not: points 1 and 2.
Checked and sound: `efficiency`. The old value and time do stay after a meter dies, but the refusal is set at the next cycle, so the row leaves Fine (read: `thermal_learning.py:1035`, `:1042`, `:1101`). `other_heat` with a dead tank sensor is Cannot tell (run).

## 3. False alarms in v12

| case | result |
|---|---|
| tank at 30 °C between two windows (solved at 11, 14 and 22 hours after the test's start) | Shown, 20 °C needed. Inside the window, 45 °C needed: Look here, rightly |
| warm summer day, 26 °C indoors, every solved house and symptom | none |
| colder night on purpose: 4 °C allowed drop, 15.4 °C in the room | Shown, against 13.0 °C for that hour. By day at 17.2 °C: Shown, against 17.0 °C |
| combi tank, room at 18.7 °C, as v12 plans it | Shown |
| two zones on a combi tank at -15 and -20 °C, tank at 42 and 30 °C | no false alarm; the honest naming is missing, point 3 |

## 4. The keys in v12

All 63 payload keys exist (run), as do the functions and records the note names (read). Three do not mean what the note takes them for: the two breach figures (point 1) and `drift_alarm` (point 2). One is in another scale: see the notes.

## 5. Is it the smallest design

28 rows is close. Two could go: `valve` and `saving` can never be Look here or Fine, and neither changes what the owner does next. That leaves 26. The other rows that only show something (`why_heat`, `why_water`, `commands`, `starts`) carry the cause in at least one of the six complaints or answer the symptom's question directly. Not held against the note.
Carry: r13-help-page

## Notes for the fixer

- `plan_dhw` compares two scales on a combi tank: the lowest point is the tank's, the 20 °C beside it is the tap's. The plan itself needs 21.8 °C there. Print the converted figure.
  Carry: r13-help-page
- `sensors`: one that is neither answering, nor quiet, nor on the problem list drops out of the count without a word, and the rest stay Fine. Give it Cannot tell.
  Carry: r13-help-page
- `efficiency`: a tripped alarm stays after the meter dies and is asked first (`page.py:275`), so an old alarm reads as today's. Ask the refusal first.
  Carry: r13-help-page
- `rooms`: with two zones the upper floor is called "house". Name it the upper floor.
  Carry: r13-help-page
- An owner of a combi tank who asks why it is colder since v12 sees 18.7 °C and no reason. The release notes give one, with the two settings that change it; one sentence would do.
  Carry: r13-help-page
- Numbers such as 21.764705882352942 reach the text unrounded.
  Carry: r13-help-page
- The assistant's files are still in v12, so the removal the note waits for is still ahead of step 1.
  Carry: r13-help-page

## Sibling designs

Of the open `design/r13-*` notes only per-room (`r13-per-room`, `r13-per-room-r5`) touches the same files: `coordinator.py`, `pump_arbiter.py`, `config_flow.py`, the card and the texts. The order in `design.md` section 4 covers it. None claims a help page, a command log or the two-zone weakness.
Carry: dismissed: order already settled

## Decisions

- Who may read the page: still decision: owner. The note takes "every member reads, the administrator gets the report" and keeps it in one function. The ruling is not quoted in the note, and must be before a fixer is dispatched.
  Carry: r13-help-page

## Not done

The houses are test houses, not homes. No closed run over days was made, so the hot-water shortage in point 3 was planted in the tree, not brought about; the weakness itself is taken from the release notes. The red history was not read: there is no pull request. Three helper agents used about 290,000 tokens; this seat's own count is not reported.
