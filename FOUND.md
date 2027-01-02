# Found while the design is made: R13-HYBRID-SOURCE (read on `191f58bf38f6`, prototype of the same commit)

Each was run on the prototype's own functions. Heaviest first.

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
   A help text does not make the answer true. Wanted: a charge nobody asked for (no boost, pin, cycle or planned charge) is a No with its own code; a row in section 6 for "no hot-water set-point entity".
4. **A charge the pump makes while the tank's sensor is unread passes for the source.** `fall_after` returns the record unchanged on `None`, whatever `pump_heats` says. Track: fallen, charged to 50, cooled to 46, sensor
   unread while the pump charges, then 55: trusted. Wanted: an unread tank with a charge asks for a new charge and a new turn, `(-inf, ...)`.
5. **The reason is a raw word.** `refusal` and `freeze_reason` on the same sensor have translated states (`state_attributes` in `strings.json`, six languages); `hot_water_reason` has none in commit 5's list. README's table
   of the hybrid entities names that sensor's attributes. Both belong in commit 5.
