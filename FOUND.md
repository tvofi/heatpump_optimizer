# Found while the design is made: R13-HYBRID-SOURCE (frozen head `0276afdb7251`; the tracks of 2, 3 and 4 run again on the frozen head's prototype)

1 to 4 and 8 were run on the prototype's own functions, 5 to 7 are read. The order of weight is in RESULT.md.

1. **One reading below the minimum is enough to hand a healthy boiler's tank back, and that is an ordinary dip.** A burner needs minutes to start and the cycle reads every half hour. `spike/handback.py` cannot show
   it: its boiler warms the tank inside the step in which it starts. Minute by minute, the designer's draws, `fall_after` on half-hour readings, 30 days, 4 draws, the kindest pump (it charges only when the tank is short):

   | healthy boiler, minutes to start | the rule: share of time trusted, hand-backs, pump's heat a day | a short reading counts only if the one before was short too |
   |---|---|---|
   | 45 to 50 C (set-point 50, 5 K), 12 kW, 5 | 0.42, 29, 2.9 kWh | 0.87, 5, 0.6 kWh |
   | same, 10 | 0.35, 31, 4.2 kWh | 0.78, 7, 1.2 kWh |
   | 46 to 55 C, 12 kW, 10 | 0.71, 24, 1.4 kWh | 1.00, 0, 0 |
   | 48 to 56 C, 3 kW, 5 | 0.75, 16, 1.6 kWh | 0.91, 5, 0.4 kWh |
   | 50 to 60 C, 12 kW, 10 | 0.95, 4, 0.2 kWh | 1.00, 0, 0 |

   Tank under 45 C in the use windows, K h a day: 0.78 against 0.97, 1.76 against 2.39, 1.00 both, 0.49 against 0.87, 0.09 both. A boiler dead from day 2: 3.58 against 3.79, which is 6 K h once.
   The default minimum is 45 C, so a boiler set to 50 C is the common house and keeps most of #5164. Wanted: a hand-back on the second short reading in a row (or on a tank short for a quarter of an hour, once the
   step pass reads every minute), and the lag in the driven tank.
2. **A dead boiler is trusted again whenever the season switch's entity drops out once.** `cycle_fields` forgets `fall` on every availability code, `unknown` and `stale` too, not only on off and on as shape 2 says. Track:
   tank 52, 44 (handed back), the pump charges to 54, switch `unavailable` for one reading, 52.5 and on: "the source" again, and the tank falls to 44.5 once more. A boiler that has failed is the one whose entity drops
   out. Wanted: forget on `off` and `disabled` alone. One test row a code.
3. **The answer stays "the source" while the pump itself is seen making the hot water.** `pump_heats` counts only after a fall. Duty control is off by default (`DEFAULT_PUMP_DUTY_MODE`), so nothing gates the pump's own
   thermostat there, nor in control where no hot-water set-point entity is mapped. Such a house gets a plan, a cost, and a fuse and peak reckoning without the 4 to 5 kWh a day the pump does draw; today they are in it.
   A help text does not make the answer true. Outside control `charging` is the plan's own first step, so the pump's charge is never seen there; the pump's report (`pump_signals`) can tell. Wanted: where that report is read, a charge nobody asked for (no boost, pin, cycle or planned charge) is a No with its own code; a row in section 6 for "no hot-water set-point entity".
4. **A charge the pump makes while the tank's sensor is unread passes for the source.** `fall_after` returns the record unchanged on `None`, whatever `pump_heats` says. Track: fallen, charged to 50, cooled to 46, sensor
   unread while the pump charges, then 55: trusted. Wanted: an unread tank with a charge asks for a new charge and a new turn, `(-inf, ...)`.
5. **The reason is a raw word.** `refusal` and `freeze_reason` on the same sensor have translated states (`state_attributes` in `strings.json`, six languages); `hot_water_reason` has none in commit 5's list. README's table
   of the hybrid entities names that sensor's attributes. Both belong in commit 5.
6. **The help text says what holds only for a steered pump, and leaves out what section 6 says it says.** Section 6, "pump not steered": "the help text says to set it below the source's". The text of commit 5 has no such
   sentence, and its "The pump then heats the tank only while its sensor reads below the hot-water minimum" is not true of a pump in its own thermostat's hands, which is the default. Wanted: both said in the text.
7. **The fuse advisor reads a held tank as a house without hot water.** `_maybe_run_fuse_advisor` asks with the record the solve ran on and skips only what the pump's mode blocks ("a suppressed channel is not evidence
   about the house's demand"). A held tank is a suppressed channel without such a mode, so the advice on a smaller main fuse comes from a horizon with the hot water taken out. The day the boiler stops, the pump makes it
   again under that fuse. Wanted: a held tank skips the advisor as a blocked mode does, or it asks with the tank given back; a row in section 6.
8. **The one fall of a dead boiler is once only if a charge is remembered, and the prototype does not remember it.** The driven tank of section 4 keeps every charge between two readings; `cycle_fields` is told
   only whether one runs now, and outside control that is the first step of the plan before. Minute by minute, a boiler dead from day 2, `fall_after` on half-hour readings, charges of 9 kW (6 kW) of heat placed in either
   quarter after a reading, 28 days, 4 draws:

   | what the rule is told | hand-backs | K h under 45 C in use windows, a day |
   |---|---|---|
   | a charge since the reading before | 1 (1) | 0.90 (1.16) |
   | the plan's first step at the reading before | 30 (19) | 1.84 (1.81) |
   | whether one runs at the reading | 17 (21) | 1.41 (1.92) |

   So the dead boiler is trusted again almost every day. The open points name this and give it to R13-SEAM-STEP-PASS, which has no branch. `duty_switch.note_charge` runs on every pass already: one flag on its record,
   raised there and cleared when the solve has read it, keeps the fact in this group, and its test goes into commit 2.
