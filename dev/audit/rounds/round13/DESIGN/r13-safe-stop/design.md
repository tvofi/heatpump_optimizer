# R13-SAFE-STOP: an off that ends by itself once nobody sends it again

Base `01e5fb170141` of `handoff-wip/r13-hold-ledger-wip`, with the write door in it; main `33fe6194ce6a`. ADR-R13-001, scenario S3; example #4243. Design only: `spike/spike.patch` applies to that base and is not for merging. Every figure is from `spike/rig.py`: the real cycle, minute tick, arbiter pass and ledger, with a simulated relay and a fixed plan of three pauses, 11 h in all.

_Work in progress, 01:17Z. Every figure below was measured at the base named above; all parts are being run once more on the final spike, which got the second half of S4 last. Not yet counted: the architecture score, and the own suite of the repository on the spike._

**In short.** A new field beside the power switch says after how many minutes the switch comes on by itself. With it, the off is sent again in time while it should stand, and the pump's own mode and set-points are put back before each off. When Home Assistant dies nobody sends the off again, the switch comes on, and the pump finds the values of its owner. Without the field nothing changes. The settings check says for each device what a stop leaves, and "not covered" where nothing brings the heat back.

## What is wrong today

An orderly stop switches the pump on. A crash, a power cut or a lost network does not: the off stands until somebody comes. A relay with a timer is not the answer by itself. Of the 660 paused minutes of a day in which Home Assistant may die, those after which the pump is on again and set to heat the rooms, relay time 120 min:

| the optimizer steers | no timer | timer, today | timer and field |
|---|---|---|---|
| the switch only | 0 | 660 | 660 |
| mode and set-points, alone or with curve, valve and the rest | 0 | **0** | 660 |
| the mode only | 0 | 420 | 660 |

The switch comes on, but the pump stands on hot water only, or on the lowest set-point. Two more harms today where the relay has a timer and nobody can say so: a 30 min relay starts the pump 14 times a day instead of 3, and **a person's own off is sent again** by the cycle, which starts its timer and ends it.

## Owners

| fact | owner |
|---|---|
| the time N until the switch comes on by itself | the house: `heat_pump_switch_return_minutes`, 30 to 240, suggested 120, empty = none |
| every order to the switch, when the last one went out, whether it goes out again | **new** `power_switch.py`; `switch_supply`, its one writer, moves there from `pump_arbiter.py` |
| that the switch was seen to come on at N | the same module, in the ledger's store, with entity, N and date |
| what is lent back before such an off; what a stop leaves, per device | the exit table `off_restore.HOLDS`: a new exit `timed_off`, and one column |
| whether the pump shall run | unchanged: the cycle and the step tick. The renewal sends their off and decides nothing |
| the lines in the settings check | `setup_check.py`, one rule more |

## Shape

Before: plan, off, sent again every cycle whatever the switch does.
After, with N: mode and both set-points are lent back and the off is sent, under the arbiter's lock. The minute tick asks `off_again` and sends the same off through the same gates.

- **S1 Only what is entered.** `limit()` is None without N, and for a helper or a thermostat in the switch's place, which pass no repeated order on. Every path is then today's.
- **S2 A quarter of N.** Asked every minute, sent when the last order is N/4 old: 22 orders a day at N = 120, as many as today, 44 at 60, 83 at 30. Two orders lost in a row are borne, and so is an outage of 3N/4 (22, 45, 90 min): a crash and restart within it costs no start. An order each minute, as the group's entry has it, is 660 a day; at a third, two lost orders gave a start.
- **S3 Too late is too late.** No off is sent from 2 min before N to 5 min after. The switch comes on, the minimum run of 10 min holds, the cycle resumes the pause. Without this rule a slow reading gave runs of 1 min: 64 starts in place of 31 over 31 gaps.
- **S4 Only our own off, and only while it is our last word.** An off the ledger does not hold gets no order, so no timer starts. And none goes out while the last order that landed was our on (`Hold.written`): the tick that switched the pump on sent an off after it, in the same minute, where the switch's reading came late, and the pump lost a quarter of an hour.
- **S5 Lent, not ended.** The exit writes the value before and keeps the hold. Ended, the next arm took the 25 that a sleeping pump shows for the owner's 45. The tank is lent too: its set-point stood on its gate in 480 of the 660 minutes. A value that cannot be written is logged and the off goes, as today.
- **S6 An off just sent counts as off** for 60 s. Without it a slow switch let the arbiter take the values back, and the room heat stayed blocked as today.
- **S7 Seen, then trusted.** Until the switch has come on by itself at N, no off is sent again before N: the first long pause is the test and costs one start of at least 10 min. What was seen counts for 60 days and for this entity and N only. Still off at N + 5: noted as "did not come back".

**Hung solver:** the gates refuse once the plan is stale (three cycles, at least 90 min), so the pump is back 90 min + N after the last plan at the latest. That is later than the same relay today (180 min after the hang, not 90); without a timer it is never. **Fault:** the gate's "leave", no order, the switch comes on. **Lost network** counts as a stop.

## The lines in the settings check

Rule `home_assistant_stops`, one line per device that this configuration commands by the ledger's own test, none in a home that only shows a plan:

- switch, seen: **fits**, "came on by itself after 120 min, 2 January"; not seen: **not judged**, "not seen yet: it needs a pause longer than that"; no N: **not judged**, "not covered: an off stays until Home Assistant is back"
- switch that did not come back, or comes on at another time than N twice alike, or although told again: **question**, the only answer that raises a repair
- mode and set-points: "back before each off; in a hot-water run the pump stays on hot water" (120 min of the day in the rig). Curve, valve, frequency: "keeps its last value, so less heat"
- **heating circulation pump: "not covered"**. Above 0 °C and in warm rooms it is off in a pause (630 of the 660 minutes) and stays off, so a pump that comes back warms no room. The switch then does not say "fits" either. Its recipe is a timer on its own relay.

## What a home sees on updating

One line per steered device in the settings check, no repair, the same orders. Every call of a day with its minute and value, base against spike with the field empty, is identical in all twelve houses: everything; switch only; mode and water; mode only; curve only; no switch; no room sensor; no hot water; two zones; fixed valve; helper as switch; Off from 08:00. With the field set, every house with a real switch gets 660 of 660, a helper none, and its calls stay identical. The rig replays a fixed plan, so "no room sensor" and "two zones" give the calls of the first house: they pin that nothing new reads them.

With the field, a day with three pauses has 3 more writes to the mode, 4 to the heating set-point and 3 to the tank's.

## Removed

`on_off_service`, `_send_supply` and `switch_supply` leave `pump_arbiter.py` (37 lines fewer there); nothing is kept twice. The sentence in `README.md` that the pump stays as last told, and three descriptions of the switch field that promise a return on every stop.

## Refused

- **The renewal decides anew**: a second owner of the command (ADR-R13-001).
- **A timer in Home Assistant**, or a heartbeat entity alone: it dies with it, or needs a script in every house. The heartbeat is a recipe for ESPHome, where it covers the hot-water run too.
- **Trust the entered time**: a wrong one is a cold house that reads as covered.
- **Keep a pause through an orderly stop**, now that it would end by itself: the stop may be for good.
- **A repair for "not covered"**: it would ring in every house that steers, for what it always did.
- **Lend back curve, valve, frequency, circulation**: their writers go on in a pause and would take the value back within a cycle; mode and set-points rest while the switch is off. Keeping the circulation pump on through every timed pause costs its power and, behind a store tank, the stored heat.

## Needs from the groups beside it

- **Hold ledger**: `Restorer` gets one callback (a held switch came on by itself), `_restore_one` one branch. The time of the last off belongs beside `Hold.written`, so that an outage in which the switch stayed off is seen at the start. Its warning that a hold "ended without switching back on" is untrue when the relay came on meanwhile.
- **Write door**: `switch_supply` stays its only caller for the switch.
- **Power loop**: before this one; no common line. **Bare valves**: a valve that may stay shut is "not covered" in the new column, like the circulation pump.

## Tests and mutation

In `tests/features_actuation.py`, each red on the base: a crash in every minute of the day; a day with a 30 min relay; a person's off; the gaps of S3 with a slow reading; two lost orders; a pump that reads 25 while off; a switch whose reading lags, also at a switch-on by the minute tick; an early cut-off longer than N; the proof and its end. In `tests/setup_check.py` the lines, in six languages; in `tests/config_flow_steps.py` the field. `tests/golden/config_flow.json` gains the field; no value-bearing golden moves. Mutants: each comparison of `off_again`, `came_on` and `going_off`, the lock, the order of lend and off, the branch that keeps the hold.

Every site that orders the switch: `grep -n "switch_supply(" custom_components/heatpump_optimizer/*.py` gives the cycle and the early cut-off; the renewal goes through the cycle's.

**Not in the spike:** the field's form, the lines and texts, the switch that comes on at another time, the time of the last off in the store (there in memory).

## Commits

1. The move alone: `power_switch.py`, no behaviour (`tests/entities.py` names the new owner).
2. The red tests, the option key, S1 to S7, the exit and the callback.
3. The lines, the column, the field, the texts in six languages.
4. `docs/setup.md` "If Home Assistant stops", with a recipe per relay (`spike/recipes.md`), the corrected sentences, a fifth issue form that asks whether we may print it.
5. The worked example of #4243, **only after its author has answered**.

Size M. Place: `pump_arbiter.py` and `off_restore.py` after R13-SEAM-HOLD-LEDGER and R13-SEAM-POWER-LOOP, before R13-NZONE-BARE-VALVES.
