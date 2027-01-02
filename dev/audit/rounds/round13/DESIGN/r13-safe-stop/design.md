# R13-SAFE-STOP: an off that ends by itself once nobody sends it again

Base `b0f0e2cc516a` of `handoff-wip/r13-hold-ledger-wip`, with the write door in it; main `33fe6194ce6a`. ADR-R13-001, scenario S3; example #4243. Design only: `spike/spike.patch` applies to that base and is not for merging. Every figure is from `spike/rig.py` unless it says otherwise: the real cycle, minute tick, arbiter pass and ledger, with a simulated relay and a fixed plan of three pauses, 11 h in all. They were taken at `01e5fb170141`; the null control, the crash day, the late orders, the person's own off and the late reading were repeated on the base above, with the same result.

**In short.** A new field beside the power switch says after how many minutes the switch comes on by itself. With it, the off is sent again in time while it should stand, and the pump's own mode and set-points are put back before each off. When Home Assistant dies nobody sends the off again, the switch comes on, and the pump finds the values of its owner. Without the field nothing changes. The settings check says for each device what a stop leaves, and "not covered" where nothing brings the heat back.

## What is wrong today

An orderly stop switches the pump on and no more: mode and set-point stay as the plan left them, so a house that steers them gets room heat after none of its 660 paused minutes (the reviewer's run). A crash, a power cut or a lost network does not even switch it on. A relay with a timer is not the answer by itself. Of the 660 paused minutes of a day in which Home Assistant may die, those after which the pump is on again and set to heat the rooms, relay time 120 min:

| the optimizer steers | no timer | timer, today | timer and field |
|---|---|---|---|
| the switch only | 0 | 660 | 660 |
| mode and set-points, alone or with curve, valve and the rest | 0 | **0** | 660 |
| the mode only | 0 | 420 | 660 |

Two more harms today where the relay has a timer and nobody can say so: a 30 min relay starts the pump 14 times a day instead of 3, and **a person's own off is sent again** by the cycle, which starts its timer and ends it.

## Owners

| fact | owner |
|---|---|
| the time N until the switch comes on by itself | the house: `heat_pump_switch_return_minutes`, 30 to 240, suggested 120, empty = none |
| every order to the switch, which was the last and when, whether it goes out again | **new** `power_switch.py`; `switch_supply`, its one writer, moves there from `pump_arbiter.py` |
| that the switch came on at N, and that a repeated off held it off past N | the same module, in the ledger's store, with entity, N and date |
| what is lent back before such an off; what a stop leaves, per device | the exit table `off_restore.HOLDS`: a new exit `timed_off`, and one column |
| whether the pump shall run | unchanged: the cycle and the step tick. The renewal sends their off and decides nothing |
| the lines in the settings check | `setup_check.py`, one rule more |

## Shape

Before: plan, off, sent again every cycle whatever the switch does.
After, with N: mode and both set-points are lent back and the off is sent, under the arbiter's lock. The minute tick asks `off_again` and sends the same off through the same gates.

- **S1 Only what is entered.** `limit()` is None without N, and for a helper or a thermostat in the switch's place, which pass no repeated order on. Every path is then today's.
- **S2 A quarter of N.** Asked every minute, sent when the last order is N/4 old: 22 orders a day at N = 120, as many as today, 44 at 60, 83 at 30. An order each minute, as the group's entry has it, is 660. Two orders lost in a row are borne; at a third of N they gave a start. A crash and restart within 21, 44, 89 min (N = 30, 60, 120) costs no start. At 120 a stall of an hour costs none, one of 80 min or more costs one: the plan is stale by then and the off waits for the next cycle.
- **S3 Too late is too late.** No off is sent from 2 min before N to 5 min after. The switch comes on, the minimum run of 10 min holds, the tick resumes the pause (S7). Without this rule a slow reading gave runs of 1 min: 64 starts in place of 31 over 31 gaps.
- **S4 Only our own off, and only while it is our last order.** An off the ledger does not hold gets no order, so no timer starts. None goes out after an on of ours, landed or not, while an order is owed, in Off or in a pause. The order is noted before the call, never read from the switch: where its reading came late, the tick that switched the pump on sent an off in the same minute, and the pump lost 15 min.
- **S5 Lent, not ended.** The exit writes the value before and keeps the hold. Ended, the next arm took the 25 that a sleeping pump shows for the owner's 45. The tank is lent too: its set-point stood on its gate in 480 of the 660 minutes. The lend, its wait for the lock included, has 10 s; then the off goes, lent or not. After a refused off the values go back once, and the off is tried bare until one lands; the next renewal lends. Lending at every try made 43 writes in three hours in place of 1 (the reviewer's run).
- **S6 An off just sent counts as off** for 60 s. Without it a slow switch let the arbiter take the values back, and the room heat stayed blocked as today.
- **S7 Seen, then trusted.** Until the switch has come on by itself at N, no off is sent again before N: the first long pause is the test and costs one start (10 min on; 60 at N = 60 under a cycle of 120; the four starts of F9 came from a plan the rig let go stale). The next one shows whether a repeated off holds past N. A switch that came on by itself while the off stands counts as an owed off (`supply_owed`): the tick asks again once the minimum run is over, not first at the next cycle. What was seen counts for 60 days and for this entity and N only. Still off at N + 5: noted as "did not come back".
- **S8 Real minutes.** Every age is taken with `drift.utc_elapsed_seconds`. Wall-clock minutes are wrong on the two nights when the clock changes, and would note a good relay as "did not come back".
- **S9 An orderly stop lends too, with the field**: the same exit, after the switch is on. That also covers a stop in a hot-water run.

**Hung solver:** the gates refuse once the plan is stale (three cycles, at least 90 min), so the pump is back 90 min + N after the last plan at the latest. That is later than the same relay today (180 min after the hang, not 90); without a timer it is never, because the stale exit runs from the cycle only. That is not built here; it is carried to the coordinator as a cold house without an owner. **Fault:** the gate's "leave", no order, the switch comes on. **Lost network** counts as a stop.

## The lines in the settings check

Rule `home_assistant_stops`, one line per device that this configuration commands by the ledger's own test, none in a home that only shows a plan:

- switch, both seen: **fits**, "came on by itself after 120 min, 2 January"; else **not judged**, "not seen yet: it needs two pauses longer than that"; no N: **not judged**, "not covered: after a crash an off stays until Home Assistant is back"
- switch that did not come back, or comes on at another time than N twice alike, or although told again: **question**, the only answer that raises a repair
- mode and set-points: "back before each off" only where the last lend landed and the mode lent heats rooms (`MODES[before].space_heat`), else "not covered"; "after a crash in a hot-water run the pump stays on hot water" (120 min of the day). No N: "an orderly stop leaves them as the plan had them". Curve, valve, frequency: "keeps its last value, so less heat"
- **heating circulation pump: "not covered"**. Above 0 °C and in warm rooms it is off in a pause (630 of the 660 minutes) and stays off, so a pump that comes back warms no room. The switch then does not say "fits" either. Its recipe is a timer on its own relay.
- disinfection switch: its record stands outside `HOLDS`, so the rule asks that record too: "after a crash in a run it stays on"

## What a home sees on updating

One line per steered device in the settings check, no repair, the same orders: every call of a day with its minute and value, base against spike with the field empty, is identical in all twelve houses (everything; switch only; mode and water; mode only; curve only; no switch; no room sensor; no hot water; two zones; fixed valve; helper as switch; Off from 08:00). The rig replays a fixed plan, so "no room sensor" and "two zones" pin only that nothing new reads them. With the field, every house with a real switch gets 660 of 660, a helper none, and a day with three pauses has 3 more writes to the mode, 4 to the heating set-point and 3 to the tank's.

## Removed

`on_off_service`, `_send_supply` and `switch_supply` leave `pump_arbiter.py` (37 lines fewer there); nothing is kept twice. The sentence in `README.md` that the pump stays as last told, and three descriptions of the switch field that promise a return on every stop.

## Refused

- **S9 in every house**: without the field a house would get other orders than today at each restart. Its line says what a stop leaves.
- **The renewal decides anew**: a second owner of the command (ADR-R13-001).
- **A timer or a heartbeat in Home Assistant**: it dies with it, or needs a script in every house. It is a recipe for ESPHome, where it covers the hot-water run too.
- **Trust the entered time**: a wrong one is a cold house that reads as covered.
- **Keep a pause through an orderly stop**: the stop may be for good.
- **A repair for "not covered"**: it would ring in every house that steers, for what it always did.
- **Lend back curve, valve, frequency, circulation**: their writers go on in a pause and take the value back within a cycle. A circulation pump kept on costs its power and, behind a store tank, the stored heat.

## Needs from the groups beside it

- **Hold ledger**: one callback on `Restorer` (a held switch came on by itself), one branch in `_restore_one`, the time of the last off beside `Hold.written`. Its warning "The last run ended without switching %s back on" is untrue when the relay came on.
- **Write door**: `switch_supply` stays its only caller for the switch. **Pause**: one state more in which nothing is renewed. **Bare valves**: a valve that may stay shut is "not covered" in the new column.

## Tests and mutation

In `tests/features_actuation.py`, each red without its rule: a crash in every minute of the day; a 30 min relay; a person's off; the gaps of S3 with a slow reading; two lost orders; a pump that reads 25 while off; a late reading, also at a switch-on by the minute tick; an on that raises; a relay that refuses the off for three hours; a mode select that hangs; Off after a failed give-back; both clock nights; an orderly stop in every minute; an early cut-off longer than N (off 30 of 115 min on the base, 115 on the spike); a switch that comes on by itself under a long cycle; the proof and its end. In `tests/setup_check.py` the lines, in six languages; in `tests/config_flow_steps.py` the field. `tests/golden/config_flow.json` gains the field; no value-bearing golden moves. Mutants: each comparison of `off_again`, `came_on` and `going_off`, the lock, the order of lend and off, the branch that keeps the hold.

Every site that orders the switch: `grep -n "switch_supply(" custom_components/heatpump_optimizer/*.py` gives the cycle and the early cut-off; the renewal goes through the cycle's.

## The live review, and what is open

`probe/pre-t-par-e-safe-stop`, F1 to F10: all taken. F1 in S9, for houses with the field only; F2 and F4 in S5; F3 in S8; F5 in the lines; F6 and F9 in S7; F7 and F8 in S4; F10 in the lines. **Of these the spike has only the first half of F7, the late reading. The rest is designed and not run.**

Nor is in the spike: the field's form, the lines and texts, the switch that comes on at another time, the time of the last off in the store (there in memory).

Architecture score, base against spike: one row moves, `dead_members` 0 to 1 (dS -1.0). It is `came_back`, which reads the proof for the settings check and has no reader before commit 3. Structure budgets: over by one each in `class_excess_loc` (the new field's line), `dead_top_level_symbols` (`came_back`) and `functions_cc_over_15`; `module_excess_loc` falls by 37.

Not measured: a real relay and a real pump; the repository's own actuation suite on the spike (the base alone did not finish it in 20 min).

## Commits

1. The move alone: `power_switch.py`, no behaviour (`tests/entities.py` names the new owner).
2. The red tests, the option key, S1 to S9, the exit and the callback.
3. The lines, the column, the field, the texts in six languages.
4. `docs/setup.md` "If Home Assistant stops", with a recipe per relay (`spike/recipes.md`), the corrected sentences, a fifth issue form that asks whether we may print it.
5. The worked example of #4243, **only after its author has answered**.

Size M. Place: `pump_arbiter.py` after R13-SEAM-HOLD-LEDGER and R13-SEAM-POWER-LOOP, before R13-SEAM-STEP-PASS; `off_restore.py` after R13-PAUSE, before R13-NZONE-BARE-VALVES.
