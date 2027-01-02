Design review: revise f43e4d25e1d99346afecd8bea81c20ce85e118b1 class-open

Lines are those of the note's base `869c7fca3aa2`. Measured with my own houses and scripts (`rev.py`, `roll.py`, `two.py`, `cyc.py`, beside this file): the prototype on that base, its planner part on hot-water-step's real code in work (`ec1084575a49`), and whole cycles through the real entry.

The shape holds: one record, one requirement, one way to ask, a water heater that keeps nothing, and no wish changes nothing. What does not hold is section 1's "nothing after the requirement knows a wish exists". Four places after the requirement or beside it decide on hot water and do not fit a wish (points 1 to 4), and the dial undoes a wish still ahead (point 5). Each breaks a sentence of the note; each is a small change.

## Points

1. `class-open` `dhw_planner.py:1138`; section 4 "external heat among them". With another heat source on, or the peak guard, every solve drops the charges of its next two hours wherever that step's own need is covered. The wish raises only its own step and the one before, so its run-up is dropped. 200 l, 45 C by 19:00, asked at 14:00: the plan says 39.8, the charge comes at 18:45 in the dear hours, 1.77 SEK instead of 0.81. 300 l at 38 C: 44.1 at 19:00, 45.2 a step later. (The source gives the tank nothing here, and the plan reckons so too.) R13-HYBRID-SOURCE's note counts on the pump charging for a hot-water wish while the other source heats. **Fix wanted:** the run-up of a wish does not count as covered while the coasting tank is under the wish at its time; and a line that says whether the peak guard yields to a wish.
2. `class-open` `thermal_model.py:967` and `most_c`; section 2.4 "a pump that cannot reach it is never asked, and does not pay (ruled)". For a tank of its own the limit is the set-point alone; only the combi stores know the pump's outlet limit. Set-point 50, outlet 45: a full tank gives 44.9 for 2.79 SEK more a day, 49 C gives the same 44.9 for 4.53. Through the entry (55, outlet 48): heater's maximum 55, 54 C accepted, 45.8 expected. The note's table has the limited pump for mixed and layered only. **Fix wanted:** one property, the lower of the set-point and what the outlet gives, read by the refusal, the heater's maximum and the wish's floor. Not by changing `dhw_tank_setpoint` itself: that moves plans with no wish.
3. `class-open` `boost.py:1044`; section 6 "released inside the wish as inside a window". A block lets go only from the due time on, and only with the tank at the everyday minimum or under it, never at the wish's own temperature. Six-hour block, minimum 40, 50 C by 19:00: tank 38, let go at 19:02, over 50 at 19:32; tank 42 and 47, never: the wish ends at 20:00 with 40.8 and about 46. When asked, the plan says 50 to 52 at 19:00 and "4 slots planned"; the action is a block all along. `block.py` asks for now with a tank at 39, the one case that lets go. **Fix wanted:** say who wins. The wish: compare with its temperature, from the start of its charge. The block: the expected temperature counts it and "why it waits" names it.
4. `class-open` `optimizer.py:5139`; section 6 "pins win and the shortfall is shown". The code does the opposite: the release reads the requirement, the wish is in it, so a person's Off is lifted. Off from 14:00 for five or seven hours, 45 C by 19:00: with no wish nothing is released (200 l; 500 l in two zones), with it every step up to the due time. **Fix wanted:** choose one. Pins win: the release reads the requirement without the wish. The wish wins: the answer names the hours it lifts.
5. `class-open` `hot_water_by.py` `ask` and `water_heater.py`; section 2.1 "the answer names the old". The dial is an ask for now under the same key, so it deletes a wish still ahead, and a dial has no answer. 52 C by 19:00, then the dial to 44 at 12:07: met at 12:22, both gone, 19:00 falls from 52.4 to 43.1, nothing is said. **Fix wanted:** an ask for now never removes one still ahead. The record holds one per kind and target, so the dial can have its own target and the plan read both. Two timed asks may replace each other with the old one named, as written; then the documentation says that an automation asks for the next time after the last one has passed (#4242, "two close deadlines").
6. `harness` `spike/matrix.py`, sections 4 and 7. 9 of its 43 houses are over 45 C with no wish and the other 34 lack 0.1 to 1.5 K; all ask at midnight for five or ten hours on, so point 1's two hours are never reached (that house has a tank at 58 C). The away row has a tank at 46.8. **Fix wanted:** each row first shows the same house missing the temperature without the wish, by several charge steps, asked both half a day and under two hours ahead; and failing tests for points 1 to 5: source on, peak guard on, own tank with a low outlet, block with the tank over the minimum, Off over the run-up, the dial with a wish standing.

`decision: orchestrator` HOT-FILES has a place for this group in `dhw_planner.py` and `__init__.py` only. It also edits `wishes.py`, `boost.py`, `services.py`, `store_schema.py`, `dhw_schedule.py`, `thermal_model.py`, `coordinator.py`, `pump_arbiter.py`, `pump_schedule.py`, `strings.json` and now `optimizer.py`. "Order as in HOT-FILES" (section 7) therefore names no order for them. Proposed: after R13-TIMED-WISH and R13-HOT-WATER-STEP in each, and before R13-HYBRID-SOURCE where both stand.

No decision for the owner: the three in section 8 are taken, and the points ask for none.

## What the brief asked

- **The timed wish's record** (finished, `4cc350532583`) can give what the note asks. It foresees the value field for its first reader; the wake at the due time (`next_end(now)`) is an addition the note names itself. What it cannot hold is two asks under one key: point 5.
- **Hot-water-step's design** (`760f1c82d32e`): the planner part lays on its real code without a conflict and the wish is met there.
- **The 6 SEK either way in two-zone houses is the rooms' search, not the wish.** The same house with no wish, moved by a hair (0.01 K in the room or outdoors, 0.1 % in price, 0.1 K in the tank):

| two zones | the day's bill, no wish, moved by a hair | of it hot water | with a wish of 44.9 to 45.5 C | of it hot water |
|---|---|---|---|---|
| golden house, morning window | -2.38 to +1.73 SEK | at most 0.21 | +0.45 to +1.90 | +1.93 to +2.06 |
| 500 l | -0.09 to +1.67 | 0.03 | +0.30 to +0.90 | +2.07 to +2.22 |
| layered | -0.65 to +1.33 | 0.36 | -0.09 to +0.64 | +1.05 to +1.11 |
| 300 l, spring | -0.01 to +0.09 | 0.09 | +0.33 to +0.36 | +0.32 to +0.35 |

  The solver's own score was up to 1.1 better after a hair's move than before it, so the plan it starts from is not its best.
- **No wish:** solved plan the same to the bit in 24 of 24 houses, every result field. Whole cycles, 7 homes, 6 cycles, 435 published values each: all the same; only the solve's own time differs.
- **Met in time**, 45 C by 19:00, asked at 14:00, -16 to -8 C unless named:

| house | at the tap 19:00: none, 45, full | SEK a day: none, 45, full |
|---|---|---|
| own tank 200 l | 39.8, 45.1, 52.0 | 35.12, 35.95, 37.34 |
| own 120 l, mild | 37.0, 45.1, 55.0 | 26.91, 27.84, 28.45 |
| own 500 l, two zones | 35.1, 45.1, 50.0 | 70.97, 71.27, 72.38 |
| pump of 1.5 kW, tank at 30 | 29.4, 46.5, 50.0 | 52.11 in all; the coldest room 0.04 K colder |
| away, tank at 21 | 20.9, 45.3, 52.0 | 23.28, 28.65, 30.84 |
| fuse cap; solar panels in spring | 45.5; 45.1 | +0.18; +0.13 |
| layered, and tank in tank | 36.1, 45.7, 49.0 | 36.52, 38.05, 38.94 |
| the same, two zones | 36.1, 45.7, 49.0 | 56.70, 57.13, 56.97 |
| layered, outlet 45 | 36.1, 39.7, 39.7 (limit 39.8) | 35.72, 36.64, 36.64 |
| mixed, charged below 0.7 | 34.5, 45.1, 49.0 | 39.41, 45.85, 49.11 |
| the same, two zones | 34.5, 45.1, 49.0 | 55.00, 58.41, 58.42 |
| the same, outlet 48 | 34.5, 42.0, 42.0 (limit 42.3) | 39.28, 44.67, 44.67 |
| disinfection due the same evening, one and two zones | 58.1 in all | the same plan with and without |
| own tank, outlet 45; another source on | points 2 and 1 | |

- **No tank sensor:** charged, holds its hour, ends; no second charge.
- **Away** pressed before or after: the wish is planned either way (48 C at 19:00).
- **Restart:** before its time the wish is back with the same plan; back at 19:17 it goes on for the rest of its hour; back after the hour it is gone and nothing says so. No errors.
- **When it cannot be met:** 500 l at 25 C, 2 kW, 50 C asked an hour ahead. The plan knows 33.3. The person sees the target 50, `eco` and the due time; the call answers nothing; an hour after its time the target is back at 55, the tank at 40, and nothing tells that it was missed. Section 2.6 covers the hour it stands, and is neither in the prototype nor measured.

## Notes for the fixer

- Carry: R13-HOT-WATER-WISH (item answer): let the action's answer carry the expected temperature and how much is missing. That is the one moment somebody is surely reading.
- Carry: R13-HOT-WATER-WISH (item full tank): 0.5 K ("no pump starts for less") is not the limit that counts: the note's own pump waits for 10 K, mine for 5. Start threshold known, 5 K: a full tank reads 1.3 K short (50.7 of 52). Not known, tank at 54.2 of 55: hot water is ordered for six cycles in the dear hours, the pump never starts, and the wish ends as not reached. Let a full tank count as reached where the pump would not start.
- Carry: R13-HOT-WATER-WISH (item second start): a full tank also buys a separate start of 0.15 to 0.36 kWh in the last half hour in most houses, for the last degree.
- Carry: R13-HOT-WATER-WISH (item circulation): the loop's pump stops when the wish is met, which is when the shower starts. A window keeps it running.
- Carry: R13-HOT-WATER-WISH (item due time): the due time is the end less `HELD`. Pin it: a later release with another `HELD` moves every stored wish.
- Carry: R13-HOT-WATER-WISH (item dial): `set_temperature` may come with an operation mode; the prototype drops it.
- Carry: R13-HOT-WATER-WISH (item pause): R13-PAUSE puts a pause in front of the chosen mode; "why it waits" needs it beside Off, Comfort and Boost.
- Carry: R13-HOT-WATER-STEP (item outlet): own tank, set-point 55, outlet 48, no wish: on its real code 47 of 67 SEK a day go to hot water, chasing 55. The combi stores' limit would stop it.
- Carry: R13-SEAM-OBJECTIVE (item hair): `two.py` shows the same house 2.4 SEK cheaper after 0.01 K; use it beside `hop.py`.
- Carry: dismissed: the same two-hour drop also takes the pre-heat before an ordinary window; that is today's documented choice, not this group's (item windows).

## Not checked

The null on hot-water-step's real code beyond two houses (both the same). Point 1 solved every quarter in the layered store. The effect of any fix above. A real Home Assistant, EUR and NOK areas, a store that loops its circulation, the speed on a Pi.
