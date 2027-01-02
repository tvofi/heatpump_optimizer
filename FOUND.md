# R13-PAUSE: found while the design is made

Read at `169c0d1ff6` (design/r13-pause-wip) with the draft note. "Run" = on the design's own rig (`spike/pause_runs.py`, house "all entities"). Heaviest first; each names the smallest change. Left out is what the draft says itself: boost told too early at a restart, the block's line under 15 C, the tree check on `_mode`.

## 1. In a house where the optimizer is Off, Pause and then un-Pause switches it on (run) - blocking
Who: anyone who turned the optimizer off and touches the new switch, or a scene that does.
`pause.comes_back` writes `auto` over the chosen Off at the press; taking the pause back leaves it there. Run: Off, Pause on, Pause off: mode `auto`, and the pump gets `number.dhw 40`, `number.flow 25`, `switch.hp off`. Nothing was written before the first tap.
It breaks the note's point 1 ("the chosen mode is never overwritten; taking the wish out is the whole way back"), and this press has two records again, the shape the note refuses.
Change: the switch pressed in Off is refused with a text ("The optimizer is off already; choose a mode"), and `comes_back` goes. If "on again at 16:00" is wanted from Off, give it to *Pause Until* alone, with the mode to come back to in the wish, so that taking it back gives Off.
Test: Off, on, off: mode Off, no write. "Houses" needs the row "optimizer Off".

## 2. An automation that sets a mode ends the pause (run) - blocking
Who: every house with the project's own blueprint `economy_mode_on_price_peak.yaml` (`set_mode` as the price goes over its limit and again as it comes back) or a clock automation. A service visit across 17:00 is cut, and the pump is written to while someone works on it.
Run: 20 minutes into a 3-hour pause, `set_mode economy`: pause gone; `number.dhw 40`, `number.flow 25`, `switch.hp off` written.
ADR-R13-003: only a measured room at the lowest temperature ends a pause. A person's own hand is the exception everybody expects; an automation is not.
Change: a call whose context names no user (`write_record.by_person` is the tree's test) sets the chosen mode and leaves the pause: it is the mode the pause comes back in. A person's choice ends the pause as now. An automation that means to end it turns the Pause switch off. So `async_set_mode` needs to know who asks: `call.context` in the action, the entity's own context in thermostat and switch.
Test: both callers, every mode, in a pause. "Houses" needs the row "an automation sets the mode".

## 3. One false reading of the room sensor ends the pause for good (run) - blocking
Who: houses whose sensor says 0 once (after a battery change, a restart of its gateway, a power cut during the very service visit).
Run: 3-hour pause, room 21.6; one cycle reads 0.0, the next 21.6 again: pause gone, mode `auto`, and the pump gets `select.mode Heating`, `number.flow 55`, `switch.hp on`. The same with 5.0; -127 is refused by the input's own bounds.
A block meets the same reading and is only held off until the next one; a pause does not come back. R13-MESSAGE-PATH has the same lesson for its cold alarm (two bad readings in a 21-degree house raised it, until silence and time were asked for).
Change: the cold end needs the line read in two cycles in a row (the first may ask for the next one early), or the pause is held off like a block and resumes. Test: one reading, then two.

## 4. A house with listed rooms and one cool zone can never pause (run) - blocking
Who: houses without an indoor sensor that list their rooms and keep one zone cooler, such as a cellar.
`pause._too_cold` holds the mean of the listed rooms against the first zone's floor (`comfort_floors_c(now)[0]`). Run: rooms 21.6 and 12.6, each at its own target, zone floors 19 and 11: the mean is 17.1, the line 17.8, so the press is refused as too cold whenever the house is as it should be. A block of heating there never holds either ("the room is at the safety floor"). Control, two listed rooms in one zone: accepted.
R13-MESSAGE-PATH met the same pairing (100 of 100 healthy houses alarmed) and answers it in one function, `measured_beside_floor`: the reading, and the floor of the rooms it was read in.
Change: `room_at_lowest` gets reading and floor as that pair, from one function for the cold alarm, the block and the pause, instead of `[0]`. Else the same fact has two owners. "Houses" has this row as "the first zone, the list's mean"; it needs the result.

## 5. The line lies above the floor the plan itself keeps in Economy (run)
With a minimum of 19 a pause ends at a room of 17.8: `comfort_floors_c` does not hold Economy's 1.5 K. The plan's own floor in Economy, from the solve's own numbers: 17.5 at 14:00, 17.0 at 03:00.
Run, Economy: at 17.7 the press is refused ("the lowest temperature this house is allowed", which is not true there); at 17.9 it is accepted and ends 0.1 K later.
Who: Economy houses, which the plan lets down to that floor in dear hours. In every mode a house with `night_min_offset` 2 has a plan floor of 17.0 at night; the rails and R13-MESSAGE-PATH's cold alarm leave the night's offset out too, so leaving it out here is a fair choice if the note says so.
Change: with Economy chosen, the line is Economy's floor less the margin, not plus it. Or name it as a choice, with an Economy row in the table and a true text.

## 6. The notice is gone before anyone is told (code; R13-MESSAGE-PATH's note)
`pause_cut` and its notice end at the time the person had chosen. Two hours pressed at 22:00, cut at 22:40: gone at midnight. R13-MESSAGE-PATH tells the phone at the end of quiet hours only what still stands, so this one reaches nobody: the person never learns that the pump alone let the house go cold, the one thing the notice is for.
Change: `pause_cut` stands until the next mode or pause chosen, or a day after the cut, whichever comes first.

## 7. Two duties other designs hand to the pause are not in the note (read)
- R13-THERMOSTAT, "Carries out": the pause adds its word to `waits_for` (a warmer room asked for in a pause waits "for the pause, until 14:00", not for "Off"), and the kind `room` to `_adopt_stored`'s lapse. The prototype takes out at load only the kinds it lists (`AWAY` and `_TIMED_HOUSE`), so an ended `room` or `hot_water_by` wish would come back from the file.
- R13-ALL-WELL, "Needs": a group that adds a state of the house (it names a pause) adds its row and sentence there.

## 8. A simpler shape for the end (run)
`lapse(now, kinds)` makes every caller name its kinds, changes an approved signature that R13-THERMOSTAT and R13-HOT-WATER-WISH call as `lapse(now)`, and leaves a list at load for each new kind to be forgotten in (point 7).
The rule that is needed is one exception: a kind that changes the mode ends at a cycle's start only. So keep `lapse(now)` for everybody and let it pass over `PAUSE` and `PAUSE_CUT`; only `async_settle` and the load, where no mode is running yet, take those. Run on your own test `window` (another wish pressed or taken back 3 s after the end, pauses of 45 and 120 minutes), every caller's list ignored but for this one exception: nothing written in all four cases, mode still Off; the shape you refuse writes 3 or 4 in the same run. Then none of the calls in R13-TIMED-WISH's approved prototype changes, both siblings' calls work as written, and no other group names a kind. Should Away too end only at a cycle's start, it is a third name in that one exception.

## 9. First-day questions of the builder
- New raw reads of `_mode` come in from branches built before this one: `r13-seam-lifecycle` (two: may an experiment's override act), `r13-solve-inputs` (two), `r13-seam-feeds`, `r13-message-path`, `r13-notices`, `r13-hold-ledger` (`async_cycle`). The tree check finds them; the count of 18 will be wrong. Say under "Neighbours" that commit 1 converts whatever the check lists on that day.
- `class_excess_loc` has no room: name the lines in `coordinator.py` that pay for `mode_moved`.
- *Pause* does not say what pauses. Who reads "the heat pump stops" gets the opposite. Plainer: "Pause the optimizer", in all six languages.
- In a pause the thermostat and Optimizer Active already show Off, so nobody can choose Off there to stay Off. One sentence in the documentation: move the end, or turn Pause off and then choose Off.
- The two `mode` fields of a diagnostics bundle say only `off` in a pause, so whoever reads it later cannot tell a pause from a plain Off: put the pause's end beside them (read; the bundle's other sections not searched).
