Design review: revise d8961387fe21eb771b3eef8d38a3e3a6d626c7f5

Class: product-tradeoff-regression. One point; the rest of the shape holds. Runs: `runs/` (my split of the designer's own replay).

## Revise
1. **"All is well." stands for days over a tank the house itself measures as cold.** The note says nobody measures a cold tank (Limits). The sensor reads it and the plan starts from it; only nobody judges it. In the designer's replay, where every house has a tank sensor, days of an hour or more with an "All is well" sentence (`well`, `away`, `learning`):
   - hot water never heated: 1,279 such days; on 1,133 the tank had read under 30 °C for over 4 h, on 1,093 under 25 °C.
   - pump stops without a signal: of the 1,018, 402 already say "No fault seen"; on the 616 that say "All is well", the tank had read under 30 °C for over 4 h on 398, and a room read over 2 K under its floor on 218.
   - healthy year, the control: 0 of 19,710 days for the tank; the room rule alone is no cure (495 days).
   Two causes in the note: the sentence claims more than is known, while its two siblings say "No fault seen."; and "no tank sensor" reads `well` (`kinds.out`), though hot water is then as unmeasured as the room is in `room_not_measured`, and by a comment in `sensor.py` most installs have no such sensor. PLAN.md holds that rule for rooms.
   Cure: (a) no "All is well" over a measured tank that has stayed cold: a fact from one owner, a line of its own, no notice and no phone message needed, so the ruling on the alarm stands. Count its healthy year with away, hot-water Off windows and a boost: my 30 °C and 4 h are not tested there. (b) hot water on and no tank sensor: a "No fault seen" sentence naming the hot water. (c) Limits and the year table say which sentence stood on each wrong day. If (a) waits for the planner's tank group, `well`, `away` and `learning` must open with "No fault seen." until it lands, with no green tick.
   Carry: R13-ALL-WELL

## Notes for the builder (no new round needed)
2. In Off, `measured_beside_floor` now answers None (04b1515cfc); the sketch takes `[0]` of it, a TypeError, so the line would be missing in Off. Read only, not run in Home Assistant. Test Off. Carry: R13-ALL-WELL
3. The message path has two new texts, 94 in all, 40 at `look`: `cold_unread` belongs to `cannot_see`; `price_token_refused` says "the pump may be off" and no cold message comes: `cannot_see` at least. Carry: R13-ALL-WELL
4. "None of 168 healthy cases asks anything" rests on notices put in by hand. An owner's own Off windows can leave `plan_below_comfort_floor_quiet_off` standing. Commit 1 takes the standing notices from production for each kind, as the note's open point says. Carry: R13-ALL-WELL
5. The note gives the learner's days left on the card and the account says no day number; the picture shows "About 10 days". Keep one. Carry: R13-ALL-WELL

## Held
- Predecessors now: the message path is within its budgets (`tests/structure.py` passes), so that Need is gone. `has_plan` is in R13-SEAM-ENTITIES as the note expects. The card patch applies unchanged to R13-CARD-HOUSE (8ea3c509b6, e5a4fa86be); take the pictures again there.
- One owner per fact: one module picks the state, the translations hold the sentence, the card prints it. The earlier reading's points 1, 2, 3, 6, 8, 9 and 13 are answered in the note.
- Kinds of house: 21 read; only the one without a tank sensor is worse than it should be (point 1b).

Not run: Home Assistant itself, the full replay, the previews. Decision for the lead: whether 1(a) is built here or in the tank group.
