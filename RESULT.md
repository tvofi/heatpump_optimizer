INCOMPLETE
R13-PAUSE, design review while it is made. Read at `169c0d1ff6` (design/r13-pause-wip): draft note and prototype. Still the newest head at 01:48Z and not frozen, so no verdict yet; as it stands points 1 to 4 would be `revise`. Change and test for each point: FOUND.md.

## Findings, heaviest first
1. **Blocking.** Optimizer Off, a tap on Pause, a tap to take it back: the optimizer is on and the pump is written to. `pause.comes_back`, `async_set_mode`. Should: Off again, nothing written. Run on the design's rig: mode `auto`, `number.dhw 40`, `number.flow 25`, `switch.hp off`.
2. **Blocking.** An automation that sets a mode ends the pause: every house with the project's price-peak blueprint, at each peak, in the middle of a service visit. `services.handle_set_mode`, `async_set_mode`. Should: the automation changes the mode to come back to, only a person ends the pause (ADR-R13-003). Run: 20 minutes into 3 hours the pause is gone and the pump written to.
3. **Blocking.** One false reading of the room sensor (0.0 or 5.0, one cycle) ends the pause for good; the pump is set to heat and switched on. `pause.async_settle`, `boost.room_at_lowest`. Should: two cycles in a row, or held off and resumed as a block is. Run.
4. **Blocking.** A house without an indoor sensor that lists its rooms and keeps one zone cool can never pause: the rooms' mean (17.1, each room at its own target) is held against the first zone's floor (line 17.8) and the press is refused as too cold. `pause._too_cold`. Should: the reading beside the floor of the rooms it was read in, as R13-MESSAGE-PATH's `measured_beside_floor`; the block has the same fault. Run, with a control in one zone.
5. The line that ends a pause (17.8 at a minimum of 19) lies above the floor the plan keeps in Economy (17.5 by day, 17.0 at night): a press there is refused, or the pause is cut in the house's normal range, with an untrue text. `boost.room_at_lowest`. Run.
6. The notice of a pause cut short ends at the time chosen, so one cut at night is gone before quiet hours end and the phone is never told. `pause_cut`. Should: stand until the next choice or a day. Read, with R13-MESSAGE-PATH's note.
7. Two duties from R13-THERMOSTAT (`waits_for`, the kind `room` at load) and one from R13-ALL-WELL (its row and sentence) are missing from "Neighbours". Read.
8. Simpler: `lapse(now)` as approved, passing over the two kinds that change the mode, in place of a list of kinds at every caller. Run on the design's own test `window`: nothing written in four of four cases, as with the lists.
9. For the builder: eight new raw reads of `_mode` in six branches built before this one; no room in `class_excess_loc`; the name "Pause"; how to stay Off from a pause.

## Followed and found right
- A step tick inside the first solve after the end writes nothing from Off's row (run, 45 and 120 minutes).
- No price at the end: the pause ends all the same and nothing is written in the 20 minutes after (run, 45 minutes).
- The pause is saved before the hand-back; every row of the hold ledger has its Off exit.
- Nobody can choose a mode before the stored pause is read: set-up waits for the first refresh, which waits for the book, before any entity exists.
- Off chosen on the Optimizer Active switch in a pause ends it and stays Off.
- An older release: same store version, its reader asks for known names only, so the pause is passed over.

## Not seen
The design's own open rows: seven houses by five modes, null control, architecture score, unmodified tests. R13-CARD-HOUSE and R13-FAMILY-VIEW.

Left: points 1 to 9 against the frozen note and head, the open rows of the design itself (seven houses by five modes, null control, architecture score, unmodified tests), then the verdict line.
