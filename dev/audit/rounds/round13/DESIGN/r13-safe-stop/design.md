# R13-SAFE-STOP: an off that ends by itself once nobody sends it again

Base `01e5fb170141` of `handoff-wip/r13-hold-ledger-wip`, with the write door in it; main `33fe6194ce6a`. ADR-R13-001, scenario S3; finding #5064's family, example #4243. Design only: `spike/spike.patch` applies to that base and is not for merging. Every figure is from `spike/rig.py`: the real cycle, minute tick, arbiter pass and ledger, with a simulated relay.

_Work in progress, 00:56Z. The figures below were measured at `fc364c14c2fa`, a dozen commits earlier in the same branch, and are being repeated at the base above. Repeated so far: the houses of the null control, and the column "today" of the first table. Not decided: whether the hot-water set-point is lent back too. Not yet counted: the architecture score, and the own suite of the repository on the spike._

**In short.** A new field beside the power switch says after how many minutes the switch comes on by itself. With it, the off is sent again in time while it should stand, and the pump's own mode and heating set-point are put back before each off. When Home Assistant dies nobody sends the off again, the switch comes on, and the pump finds the values of its owner. Without the field nothing changes. The settings check says for each device what a stop leaves, and "not covered" where nothing brings it back.

## What is wrong today

An orderly stop switches the pump on. A crash, a power cut or a lost network does not. And a relay with a timer is not the answer by itself. Minutes of a day in which Home Assistant may die in a pause (660), and the house is heated again by itself, relay time 120 min:

| the optimizer steers | today | with the field |
|---|---|---|
| the switch only | 660 | 660 |
| mode and heating set-point; the same with curve, valve and the rest | **0** | 660 |
| the mode only | 420 | 660 |

The switch comes on, but the pump stands on hot water only, or on the lowest set-point. Two more harms today, in a house that has such a relay and nowhere to say so: a 30 min relay starts the pump 14 times a day instead of 3, and **a person's own off is sent again** by the cycle, which starts its timer and ends it.

## Owners

| fact | owner |
|---|---|
| the time N until the switch comes on by itself | the house: `heat_pump_switch_return_minutes`, 30 to 240, suggested 120, empty = none |
| every order to the switch, when the last one went out, whether it goes out again | **new** `power_switch.py`; `switch_supply`, its one writer, moves there from `pump_arbiter.py` |
| that the switch was seen to come on at N | the same module, in the ledger's store with entity, N and date |
| what is lent back before such an off; what a stop leaves, per device | the exit table `off_restore.HOLDS`: a new exit `timed_off`, and one column |
| whether the pump shall run | unchanged: the cycle and the step tick. The renewal sends their off, it decides nothing |
| the line in the settings check | `setup_check.py`, one rule more |

## Shape

Before: plan, off, sent again every cycle whatever the switch does.
After, with N: mode and set-point are lent back and the off is sent, both under the arbiter's lock. The minute tick asks `off_again` and sends the same off through the same gates.

- **S1 Only what is entered.** `limit()` is None without N, and for a helper or a thermostat in the switch's place, which pass no repeated order on. Every path is then today's.
- **S2 A quarter of N.** Asked every minute, sent when the last order is N/4 old. Two lost orders in a row are borne, and an outage of 3N/4 (22, 45, 90 min for 30, 60, 120), so a normal restart is no stop. An order each minute, as the group's entry has it, would be 660 a day. At a third, two lost orders gave one start.
- **S3 Too late is too late.** No off is sent from 2 min before N to 5 min after. The switch comes on, the minimum run of 10 min holds, the cycle resumes the pause. Without this rule a slow reading gave runs of 1 min, 64 starts in place of 31 over 31 gaps.
- **S4 Only our own off.** An off the ledger does not hold gets no order and no timer.
- **S5 Lent, not ended.** The exit writes the value before and keeps the hold. Ended, the next arm took the 25 a sleeping pump shows for the owner's 45.
- **S6 An off just sent counts as off** for 60 s. Without it a slow switch let the arbiter take the values back, and room heat stayed blocked as today.
- **S7 Seen, then trusted.** Until the switch has come on by itself at N, no off is sent again before N: the first long pause is the test and costs one start of at least 10 min. What was seen counts for 60 days and for this entity and N only. Still off at N + 5: noted as "did not come back".

**After a hung solver** the gates refuse once the plan is stale (three cycles, at least 90 min), so the pump is back 180 min after the last plan with N = 120; without a timer it is not back at all. **A fault** is the gate's "leave": no order, and the switch comes on. **Lost network** counts as a stop.

## The line in the settings check

Rule `home_assistant_stops`, one line per device this configuration drives (`off_restore`'s own test of what a configuration commands), none in a home that only shows a plan:

- switch, seen: **fits**, "came on by itself after 120 min, 2 January"; not seen: **not judged**, "not seen yet: it needs a pause longer than that"; no N: **not judged**, "not covered: an off stays until Home Assistant is back"
- switch, did not come back, or comes on at another time than N, the same twice, or although told again: **question**, the only answer that raises a repair
- mode, set-points, curve, valve, pumps: **not judged**, "not covered: keeps its last value". For mode and set-point with a seen switch: "covered in a pause; in a hot-water run the pump stays on hot water"

## What a home sees on updating

One line per steered device in the settings check, no repair, the same orders as before. Houses, every call of a day with its minute and value, base against spike with the field empty: identical in all twelve (everything; switch only; mode and water; mode only; curve only; no switch; no room sensor; no hot water; two zones; fixed valve; helper as switch; Off from 08:00), and with the field set on a helper. The rig replays a fixed plan, so "no room sensor" and "two zones" give the calls of the first house; they pin that nothing new reads them.

With the field: 3.4 more writes a day to the mode and 4 to the set-point, for three pauses.

## Removed

`on_off_service`, `_send_supply` and `switch_supply` leave `pump_arbiter.py` (-37 lines there); nothing is kept twice. The sentence in `README.md` that the pump "stays wherever it was last told to be" and three descriptions of the switch field that promise a return on every stop.

## Refused

- **The renewal decides anew**: a second owner of the command (ADR-R13-001); it repeats the off that stands.
- **A timer in Home Assistant**, or a heartbeat entity alone: dies with it, or needs a script in every house. The heartbeat is a recipe, for ESPHome, where it also covers the hot-water run.
- **Trust the entered time**: a wrong one is a cold house that reads as covered.
- **Keep a pause through an orderly stop** now that it would end by itself: the stop may be for good.
- **A repair for "not covered"**: it would ring in every house that steers, for what it always did.
- **Lend back curve, valve, circulation, frequency**: none of them keeps a pump that is on from heating the rooms.

## Needs from the groups beside it

- **Hold ledger**: `Restorer` gets one callback (a held switch came on by itself), `_restore_one` one branch. Its warning that a hold "ended without switching back on" is untrue after an outage in which the relay came on. The time of the last off belongs beside `Hold.written`, so that it outlives a restart; in the spike it is in memory.
- **Write door**: `switch_supply` stays its only caller for the switch.
- **Power loop**: before this one; no common line. **Bare valves**: their kind names its word in the new column.

## Tests and mutation

In `tests/features_actuation.py`, each red on the base: a crash in every minute of the day; a day with a 30 min relay; a person's off; the gaps of S3 with a slow reading; two lost orders; a pump that reads 25 while off; a switch whose reading lags; an early cut-off longer than N (base 30 of 115 min off, spike 109); the proof and its end. In `tests/setup_check.py` the answers of the line, in six languages; in `tests/config_flow_steps.py` the field. `tests/golden/config_flow.json` gains the field; no value-bearing golden moves. Mutants: each comparison of `off_again`, `came_on` and `going_off`, the lock, the order of lend and off, the branch that keeps the hold.

Every site that orders the switch: `grep -n "switch_supply(" custom_components/heatpump_optimizer/*.py` gives the cycle and the early cut-off, and the renewal goes through the cycle's.

## Commits

1. The move alone: `power_switch.py`, no behaviour (`tests/entities.py` names the new owner).
2. The red tests, the option key, S1 to S7, the exit and the callback.
3. The line, the column, the field, the texts in six languages.
4. `docs/setup.md` "If Home Assistant stops", with a recipe per relay (`spike/recipes.md`), the corrected sentences, a fifth issue form that asks whether we may print it.
5. The worked example of #4243, **only after its author has answered**.

Size M. Place: `pump_arbiter.py` and `off_restore.py` after R13-SEAM-HOLD-LEDGER and R13-SEAM-POWER-LOOP, before R13-NZONE-BARE-VALVES.
