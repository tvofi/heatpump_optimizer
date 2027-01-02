Design done: c2e1d280a7dac77b80d5d122bf81efb5b7820504
R13-SAVING-HOUSE. Note: `design.md` on refs/heads/design/r13-saving-house, scripts and outputs in its `harness/`. Prototype: refs/heads/design/r13-saving-house-wip 08b290073edf14e3499b412ffc553e4ca325227f. Base origin/main 33fe6194ce.

- **Shape:** the thermostat's house is kept as its gap to the real house, per room, slab and tank, and moved one step at every settled interval. It is stored with the ledger and restarted only where there is none, after 2 h unsettled, or in a house with other zone groups.
- **Plain thermostat against itself:** at most 0.8 % of the bill in January, 1.3 % in April, 0 in July, over 16 kinds of house (today up to 498 SEK a month off).
- **The three cases, SEK a day off the truth, today and carried on:** July with open windows +2.60 and 0.00; January with the default night -13.56 and +0.18; April -8.23 and +0.34. The thermostat house in a sunny April reads -5 to +1 SEK a month instead of +12 to +58.
- **A house that truly saves:** within 3.6 % of its bill of an independent simulation, where the real house differs from the model in its heat loss.
- **The limit:** where the pump gives about a quarter more heat per kWh than the model believes and no heat meter taught it, the saving reads too high. An independent two-floor house over a January week is further off than today: +6.72 a day against -3.90. With the COP right the error over 16 such houses is -4 to +14 SEK in five days (today -65 to -30). Carry: R13-COP-LEARNER.
- **Update day:** basis 7 to 8; the open month and those before state no saving, the first whole month does. Nothing is added up across the two.
- **Plans do not change:** 57 of 57 golden scenarios as before.
- **Size M,** after R13-HONEST-SAVING; `optimizer.py` in either order with R13-SEAM-OBJECTIVE. Six structure lines and two score statements to be paid, no raise asked.
- **Not run:** a restart through the real store, a detected fire, gas beside the pump and zone groups in the whole cycle; the scoped gate; `tests/entities.py` to its end.
- **Found beside it, not built:** an open month scales "heat left in the house" up to a whole month, though it is the change of a level. Carry: R13-HONEST-SAVING.
- **Decided in the owner's place:** four points, in the note under that heading.

## Text of the issue

**Title:** The month's saving is measured against a thermostat house that is set back at every plan

The monthly saving compares the bill with the same house run by a plain thermostat. At every new plan that house is set to the target temperature then in force (`_thermostat_held_state`, called from `_compute_baseline_power` in `optimizer.py`), and the month books only that plan's first steps. Present in v12.0.0 and on main at 33fe6194ce.

Three effects, prices of the test profiles, SEK:

| house | effect | size |
|---|---|---|
| July, windows opened at 24.5 degrees, no room heat bought | the warming each plan expects from the sun is booked as saved, again at every plan | 78 a month too much, beside a bill of 52 |
| January, default schedule (19.5 degrees from 22 to 07) | the thermostat never pays for heating the house up in the morning | 270 to 460 a month too little |
| sunny April, the house run by the very thermostat it is compared with | the thermostat never keeps the sun's heat | 35 of 134 credited in ten days; should be 0 |

To reproduce: `cycle_loop.py`, `setback.py` and `identity.py` on refs/heads/probe/pre-t-review-r13-honest-saving (7478b7642d); `month.py` on refs/heads/design/r13-saving-house.
Expected: a house run as the thermostat would run it states no saving, in any month and on any kind of house; a house that saves is credited what a separate simulation of the same house gives.
Plans, comfort and the bill itself are not affected.
Months already booked cannot be recalculated: the states they started from were not stored.
