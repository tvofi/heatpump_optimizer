# R13-PAUSE: found while the design is made

Read at `169c0d1ff6` (design/r13-pause-wip) with the draft note. "Run" = on the design's own rig (`spike/pause_runs.py`, house "all entities"). Heaviest first; each names the smallest change. What the draft says itself (`lapse` by kind in R13-TIMED-WISH, boost told too early at a restart, the block's line under 15 C, the tree check on `_mode`) is left out.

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

## 4. The line lies above the floor the plan itself keeps in Economy (run)
`comfort_floors_c` holds neither Economy's 1.5 K nor the night's `night_min_offset`. With a minimum of 19 a pause ends at a room of 17.8. The plan's own floor in Economy, from the solve's own numbers: 17.5 at 14:00, 17.0 at 03:00. In the other modes it is 18.5 at night, and 17.0 with an offset of 2.
Run, Economy: at 17.7 the press is refused ("the lowest temperature this house is allowed", which is not true there); at 17.9 it is accepted and ends 0.1 K later.
Who: Economy houses, which the plan lets down to that floor in dear hours. (The night's offset is left out by the rails and by R13-MESSAGE-PATH's cold alarm too; leaving it out here as well is a fair choice, if the note says so.)
Change: with Economy chosen, the line is Economy's floor less the same margin under it, not over it. Or name it as a choice, with an Economy row in the table and a true text.

## 5. The notice is gone before anyone is told (code; R13-MESSAGE-PATH's note)
`pause_cut` and its notice end at the time the person had chosen. Two hours pressed at 22:00, cut at 22:40: gone at midnight. R13-MESSAGE-PATH tells the phone at the end of quiet hours only what still stands, so this one reaches nobody: the person never learns that the pump alone let the house go cold, the one thing the notice is for.
Change: `pause_cut` stands until the next mode or pause chosen, or a day after the cut, whichever comes first.

## 6. First-day questions of the builder
- New raw reads of `_mode` come in from branches built before this one: `r13-seam-lifecycle` (two: may an experiment's override act), `r13-solve-inputs` (two), `r13-seam-feeds`, `r13-message-path`, `r13-notices`, `r13-hold-ledger` (`async_cycle`). The tree check finds them; the count of 18 will be wrong. Say under "Neighbours" that commit 1 converts whatever the check lists on that day.
- `class_excess_loc` has no room: name the lines in `coordinator.py` that pay for `mode_moved`.
- "An older release runs on in the mode chosen" has no row in "Measured". Main's `boost.restore` reads known names only, so it should hold; one run of main's reader on the stored file settles it.
- *Pause* does not say what pauses. Who reads "the heat pump stops" gets the opposite. Plainer: "Pause the optimizer", in all six languages.
- In a pause the thermostat and Optimizer Active already show Off, so nobody can choose Off there to stay Off. One sentence in the documentation: move the end, or turn Pause off and then choose Off.
