Design review: approve 6183ae2ae68b169a2b6e7ed6ec82ad8caed17fc6

Round 2. Read: the cures and what moved. Predecessors read at hot-water-step `23c0c84286dc`, timed-wish `398e8a007299` (finished, its review asks two changes outside the record), seam-pins `30185083e612`. Scripts, patches and outputs: `round2/`. R13-HOT-WATER-WISH may be built, with the notes below. No decision is open.

## The six points
1. Source and guard: cured. On hot-water-step's newest head the planner patch applies as it stands; all 25 rows give the note's temperatures and costs. Also met, and the same plan as without the source, in layered, mixed, tank in tank, 500 l in two zones and with disinfection due (5 h and 1.5 h ahead). Too broad for a wish far ahead: note far.
2. Low outlet: cured. All 22 rows as the note; one property, three readers.
3. Block: cured by who wins. The expected temperature under a block is designed, not proven, as the note says.
4. Off: cured for an own tank, on seam-pins' new release too. Combi stores: note combi.
5. Second ask: cured by the owner's order; the built `put` already returns what it replaced.
6. Matrix: cured. Run again: at 17:30 38 of 43 rows cold, 37 met; at 07:00 6 of 42, all met. Null: 36 of 36 houses the same bits.

## Notes for the fixer
- **far.** With a source or the guard on, a wish for tomorrow lifts the holding-back now, though it would be met anyway. 200 l at 44 C, asked 14:00, 45 C by 07:00: without the wish 0 kWh in the next two hours and 48.8 C at 07:00; with it 1.06 kWh and 1.22 SEK more. Cure, proven (`cure_far_wish.patch`): judge the plan with the held-back steps taken out, not the tank left alone. That house then plans as without the wish, and all 25 rows of point 1 stay the same bits. A full tank, the default, still buys 0.4 to 1.1 kWh at once, 17 h ahead: try to narrow it, or say so. Carry: R13-HOT-WATER-WISH
- **guard.** A wish 5 h ahead may charge in the guarded hour: 300 l, cheapest hour now, 2.2 kW on average in it. Waiting that hour costs 0.93 SEK and still gives 45.6 C; a new peak can cost about 33 SEK (45 SEK per kW, three peaks). Ban the guard's hour for the wish while time is left, by the build's own `placement_ban`, so no second pass; the wish still goes first when it cannot wait. Carry: R13-HOT-WATER-WISH
- **combi.** "The wish adds nothing to it" is not so: in layered and mixed stores under their minimum the Off is lifted with or without a wish, but only with one does the pump heat in it (15:15 to 16:00). Say it in the answer and the documentation, and pin it. Carry: R13-HOT-WATER-WISH
- **record.** Drop section 2.6's rule that `lapse` passes this kind over, and the own timer. As built, a row is enough (`rec.py`): it lies on the plan, `wakes` one hour, figure `value`, waits off, pause, block. A press or a restart past the end keeps it, and the cycle is handed it after the sensors are read. `begin_cycle`'s list is thrown away in `coordinator.py` today: the notice reads it there. Met early: `finish`. Carry: R13-HOT-WATER-WISH
- **release.** R13-SEAM-PINS replaces `_safety_release_steps` by `_release_pins`: `own` is read there, in one line (`port_seam_pins.patch`, 18 rows as before). Without hot-water-step `Requirement` is still in `dhw_planner.py`. Read `own` directly: the prototype's fallback to the whole requirement would hide a lost field. Carry: R13-HOT-WATER-WISH
- **order.** R13-THERMOSTAT lands before this group in `wishes.py`, `boost.py` and `store_schema.py`, and brings `ON_PLAN` and `end_of`; section 7's order does not name it. Carry: R13-HOT-WATER-WISH
- **held tank.** Its newest note plans a tank the other source holds with no use and no standing loss, and names no wish. Show a wish above the held temperature there, met by a planned charge. Carry: R13-HYBRID-SOURCE

## Not checked
The entry prototype on timed-wish's finished code (it was written for the record before); the notices, the waiting answer and the rest of the note's own "designed" list; the far cure beyond own tanks; the guard's ban as code (shown by blocking the hour); a real Home Assistant.
