# Which sentences of the three other notes `design.md` replaces

Each group reads its own part; everything not named here stays as it is.

**R13-THERMOSTAT** (`46aa9b6b19`)
- Flow: "`wishes.EndTimer -> lapse -> refresh`" -> timer, cycle, `begin_cycle`.
- 4: "`asked_waits_for` names it; R13-PAUSE, whose pause reads as Off, adds its word there" -> the row's `waits` and the shared `waits_for`; the pause is already a word.
- 9: "`_boost` gets `room: {house | zone: {until, value, turned}}`" and "Ended while down, unreadable, or of a group that is gone: left out at load" -> `wishes.room.<target>`, the shared reader; an ended one is told at the first cycle; one of a group that is gone stands unread until the next turn of the house. `presses` stays its own.
- Commit 1 "`value`, `cooler`, the store" -> the row, and `turned` in the record. Neighbours: "adds `value` (or finds it ...)" -> `value` is there; "`lapse`: as main has it; R13-PAUSE ... adds `kinds` ... this group passes the kind. The timer: as main has it ..." -> nothing to pass or arm. "Carries out: R13-PAUSE, its word in `waits_for`" -> dropped. `settle` no longer drops rooms at a turn of the house: `put` does, and returns them for the answer.

**R13-PAUSE** (`c170d75e55`)
- Owners: "`coordinator.mode`: Off while that wish is in the book" -> `plan_mode`; `mode` stays the chosen one. "`coordinator.mode_moved`" -> `_mode_moved`, built here. "`boost.room_at_lowest`" -> `zones_read` with the pause's own line.
- 1: "While the wish is in the book `coordinator.mode` answers Off" -> `plan_mode` does. 
- 3: "So the settling alone takes a pause out", "**(D)** `Wishes.lapse(now)` ... passes over the two kinds that change the mode" -> `lies_on` the house's state.
- 4: "The ended wish stays in the book as `pause_cut` ... **(D)** Instead a day after the cut" -> `finish`; the notice alone stays, until the next ask of a pause or a mode.
- Answers: "Boost is told the chosen mode after a restart in a pause ..." and "to stay Off, turn Pause off, then choose Off" -> not needed: Off can be chosen in a pause.
- Commits 1 and 2 (reads, `mode_moved`) -> done here; Tests "both store rows" -> the shared reader's. Neighbours, first point and the thermostat's ("adds its word", "the kind `room` to what is taken out at load") -> dropped.
- Stays: refusals, the order save then hand back, a person's choice ends it, the cold line and its ten minutes, the device that was away, the surface.

**R13-HOT-WATER-WISH** (`6183ae2ae6`)
- 1: "R13-THERMOSTAT or this group, whichever lands first, adds `value`" -> it is there. "the action's answer names the one replaced" stays; it is what `put` returns.
- 3: "the page says it is not being served, by what and until when" -> by `waits_for`; "Away: an explicit wish acts" stays, as the row.
- 5: "At that time the wish timer asks for a cycle" -> the row's `wakes`; `met` only measures and calls `finish`.
- 6: "`Wishes.lapse` leaves this kind alone and only `hot_water_by.met`, run first in every cycle and in Off, takes it out" -> `begin_cycle` ends it and returns it, in Off and after a restart too; the group tells it.
- "Read again when they merge: R13-TIMED-WISH (`lapse`, `_adopt_stored`, `next_end` ...)" -> `KINDS`, `begin_cycle`, `finish`, `next_wake`; "R13-PAUSE (its kind in point 3)" -> dropped.

