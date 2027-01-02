# Live design review of R13-THERMOSTAT, at 112e855c47d3 (work in progress) and its prototype of 00:50Z

F-numbers stay. "Fix" is what the note or the prototype should say. More follows until 01:50Z.

## F1. A wish for the figure the thermostat already shows does nothing, and the first 0.3 K costs as much as 1.5 K (the finding's own class, N-dead-input)
`comfort_floor.asked_floor`: the floor moves only where `target > scheduled`. Your own sweep (`wish_plans.solve`), until 22:00, room is the mean 19 to 22 h, cost is beside the plan without a wish:

| house (shown 21) | no wish | 21 | 21.3 | 21.5 | 22 | 22.5 |
|---|---|---|---|---|---|---|
| winter_single_dhw, room / cost (31.2) | 19.51 | **19.51 / 0, no step of the plan moves** | 20.76 / +56 | 20.86 / +64 | 20.90 / +70 | 20.90 / +70 |
| everything_on (58.0) | 18.64 | **18.64 / 0** | 20.88 / +28 | 21.10 / +28 | 21.72 / +35 | 22.27 / +43 |
| shoulder_two_zone (7.8) | 20.55 | **20.55 / 0** | 21.06 / -0.3 | 21.24 / +0.4 | 21.74 / +1.5 | 22.15 / +2.8 |

Who meets it: anyone whose room stands 1.5 to 2.4 K under the 21 on the dial and who asks for 21 until tonight, by voice, by the action or by an automation. The card then says "21 until 22:00" and "not quite there", and the pump does nothing for it.
Fix: the floor follows *asked, and not a turn down* (an asked figure that is not `cooler` gives `max(low, value - gap)`), not the comparison with the schedule. Then 21 holds 20.5 and the rule has no step at the schedule's figure. The climate entity's "same figure changes nothing" may stay, but the note must say that it leaves `set 21` at a room of 19.5 dead, and why.
The note also owes the decision behind this table, in plain words: one notch up (0.5 K) is worth 1.3 to 2.5 K and can triple the day's cost, because the floor jumps from the lowest temperature to just under the wish. The other shape, floor and target both moved by what was turned, has no jump; refuse it with a figure.

## F2. The echo rule throws away a real call (proven on the climate entity, prototype)
`climate.async_set_temperature`: for a minute after the shown figure moved by itself, a call within half a degree of it is dropped without a word. Day 21, night 19.5; the coordinator's update 10 s before the call, and the other order:

| | update first | call first |
|---|---|---|
| 07:00, an automation sets 21.5 for good | shows 21, no wish, plan 19.8 all day | wish 21.5 |

Half a degree is the entity's own step, so one notch is always inside it. It is met after every switch of the schedule, after a wish's own end (the end timer publishes on that minute, 22:00, when evening automations run), and for a minute after every start and reload (`_shown` is None, so the first update counts as a move).
Fix: what a whole-degree thermostat echoes is a *whole degree beside a shown half*: drop a call only when it is a whole degree and the shown figure is not. 21.5 and 20.5 then always land. Do not count the first update after a start as a move. Write the state back and log the drop.

## F3. The day somebody turns the thermostat up, the saving reads as a loss
Your `plans-ends.tsv`, `up_stays`: saved -0.86, -10.35, -18.52, -1.64, -2.01, -21.87 (without a wish 68, 63, 40, 66, 66, 62). The reference thermostat *starts already at the wish* (`_settle_horizon`, `first`), so it never buys the climb the plan has to buy in the dear evening hours. A plain thermostat turned up at 16:00 has to climb too. I am measuring a reference that starts where the schedule stood; the note should carry the figure either way, since the card would answer a turn with "costs you 10 more than a plain thermostat".

## F4. A slow house: the heat comes after the wish has ended, and the answer does not say so
`winter_single_dhw`, +1.5 until 22:00: the wish is met 13 h after it was made, seven hours after its end; the rooms stand at 21.5 the whole night where 18.5 was planned; +70 on a day of 31. ADR-R13-004 promises the answer "not before tomorrow". `thermostat._reached_at` returns None for every instant after the end, so the card says only "Not quite there before it ends."
Fix: give the instant also when it lies after the end, and let the card say it ("There at about 05:00, after it ends"). Say in the note what such a house gets and pays.

## F5. What the note still owes (MAX-DESIGN's list)
- *What a home sees on updating*: every home's thermostat now moves by itself twice a day (21 / 19.5) where it stood still; an automation that set the thermostat and was dead so far comes alive: 21.5 without an end keeps day and night within half a degree. The release note's first line is then a thing to do: look through the automations that set this thermostat.
- Alternatives refused and why; the failing tests; the table of houses; the order of commits; what it needs from the neighbours.
- ADR-R13-004 says "the comfort weight is never touched by a wish"; section 8 keeps a turn as evidence for the learner that moves that weight (19.5 in the room, 21 shown, 22 asked: 1.5 K of "too cold"). Name it as a decision, or drop it.
