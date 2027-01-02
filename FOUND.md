# R13-PAUSE: found while the design is made

Read at `60e249c98d` (design/r13-pause-wip; no note yet). "Run" = on your own rig (`spike/pause_runs.py`, houses "all entities"). Heaviest first. Each says the smallest change.

## 1. Two taps on Pause start the optimizer in a house where it is Off (run)
Who: anyone who turned the optimizer off and then touches the new switch, or a scene that does. `pause.comes_back` writes `auto` over the chosen Off at the press, and taking the pause back leaves it there.
Run: Off, Pause on, Pause off: mode `auto`, and the pump gets `number.dhw 40`, `number.flow 25`, `switch.hp off`. Before the first tap nothing was written.
It also breaks the design's own rule (the chosen mode is never overwritten; taking the wish out is the whole way back).
Change: in Off a press of the switch is refused with a text ("The optimizer is off already; choose a mode"), and `comes_back` goes. If "Off, and back at a time" shall also work from Off, that is `Pause until` alone, the mode to come back in lies in the wish (the value field the record has room for), and taking it back gives Off again.
Test: Off, on, off: mode Off and no write. Off, on, its end: what the note says.

## 2. Any automation that sets a mode ends the pause (run)
Who: every house with the project's own blueprint `economy_mode_on_price_peak.yaml` (it calls `set_mode` as the price goes into the dear hours and again as it leaves them), and every house with a clock automation. A service visit across 17:00 is cut, and the pump's switch is written while someone works on it.
Run: 20 minutes into a 3-hour pause, `set_mode economy`: pause gone, `number.dhw 40`, `number.flow 25`, `switch.hp off` written.
ADR-R13-003 is the rule here: only a measured room at the lowest temperature ends a pause. A person's own hand is the exception everybody expects; an automation is not.
Change: a call whose context names no user (`write_record.by_person` is the tree's test) sets the chosen mode and leaves the pause; it is what the pause comes back in. A person's choice ends the pause as now. Service: `call.context`; thermostat and switches: the entity's own context. `off` from an automation then simply means: stays Off after the pause.
Test: both callers, all five modes, in a pause.

## 3. The raw field `_mode` is still read by branches being built, and in a pause it says Auto (read)
The whole shape rests on every reader asking `mode`. Nothing checks it, and the null control cannot see it: without a pause both are equal.
New raw reads, not on main: `r13-seam-lifecycle-wip` (two: whether an experiment's override may act), `r13-solve-inputs-wip` (two: `optimizer_active`, Economy's room gate), `r13-seam-feeds-wip` (price tiles), `r13-message-path-wip` and `r13-notices-wip` (the "no plan yet" notice), `r13-hold-ledger-wip` (`async_cycle`: whether everything is given back, so a device that was away at the press would keep the optimizer's value through the pause).
Change: rename the field at its four places (property, `async_set_mode`, store read, store write) to `_chosen_mode`, so a forgotten reader fails loudly instead of writing to a paused house; and one check in the tree that names those four places.

## 4. The line is not the house's own lowest temperature in Economy, nor with a deep night (run; read)
`comfort_floors_c` leaves Economy's widening and the night's offset out (`away.delivered_floor_c` says so), then 1.5 K less and 0.3 K margin: 17.8 with a minimum of 19. The plan itself may go to 17.5 in Economy, 17.0 at night there, and to minimum less `night_min_offset` at night in any mode.
Run, Economy, minimum 19: room 17.7 refused ("the lowest temperature this house is allowed"); 17.9 accepted and then ended 0.1 K later.
Who: Economy houses on their floor, which is where Economy keeps them in dear hours; houses with `night_min_offset` over 1.2 K, every night. For a block this is a hold-off that comes back. For a pause it is the end, and the text says something untrue.
Change: for the pause, take the lowest floor the house's settings give any hour in the chosen mode (or the line above, whichever is lower), same margin. One function beside `room_at_lowest`, or a parameter of it.

## 5. `lapse(now, kinds)` changes an approved record that two other designs already call (read)
R13-TIMED-WISH is approved with `lapse(now)`; R13-THERMOSTAT (`held.book.lapse(now)`) and R13-HOT-WATER-WISH (two calls) use it. The reason for the change is sound (a press of another wish must not end the pause in front of Off's action), but it belongs in R13-TIMED-WISH, before three groups build on it, not in the last one.
Change: say so in the note under "needs from others", with the one sentence of why; the thermostat's `room` and the tank's `hot_water_by` then name their kinds.

## 6. A house in Boost mode, restarted in a pause, is told a boost is running (run)
`_async_load_accuracy` hands the stored mode to `boost.note_mode_change`, not the mode in force. Run: before the restart `space_boost_active` is False, after it True, with the mode Off. Learners rest and the plan counts as overridden until the pause ends.
Change: tell it the mode in force once both restores have landed (`session_restored`), or let the settle step do it.

More follows (the hand-over at the end, the notice's owner, the houses).
