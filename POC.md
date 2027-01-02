# PoC, R13-WHAT-IF-DAY-WARMTH: does "one degree warmer by day" move the house?

**Not as planned.** The slider is to come once the new objective and the thermostat have made the day temperature move the house. Neither does,
and neither design means to: one degree more still leaves three of the study's six houses cooler on a cold, dear day. With one changed line in
the objective no house tried gets cooler. Nobody owns that line, and it needs a yes first (question 4). Without it, do not build the slider.

Stood on: objective prototype `63118c3f11`, all switches on (its newest, `a38709f9a2`, adds only notes); thermostat prototype `112e855c47` (the later
`831e49ed93` was not run); what-if page design `7c68308c94`; plan `e4dd4e526`. Houses: the study's A B C D G H and 12 more kinds, built from stored
settings by the integration itself. Plans of 24 h in quarter-hours, cold and mild days, steep and flat prices.

## Answers, dearest first

**1. Does the day temperature move the house with both in? No.** Day temperature 21 -> 22: change of the day's mean room, and of the first day's cost
in SEK. Five solves against five from one start, because a target 0.01 K higher already moves the room by up to 0.07 K (the null control).

| house, cold day, steep price | objective as it is | band held (question 3) | lowest temperature raised too |
|---|---|---|---|
| A, one zone | -0.05 K, -1.0 | +0.20 K, +2.5 | +0.71 K, +19.9 |
| B, one zone, slab | -0.08 K, -0.4 | +0.13 K, +3.9 | +0.70 K, +32.5 |
| H, one zone, hot water | -0.07 K, -1.0 | +0.14 K, +2.3 | +0.83 K, +30.1 |
| C, light | +0.12 K, +0.3 | +0.50 K, +1.3 | +0.70 K, +4.5 |
| D, two zones, hot water | +0.01 K, -0.4 | +0.01 K, -0.2 | +0.23 K, +15.7 |
| G, two zones | 0.00 K, 0.0 | 0.00 K, +0.1 | +0.39 K, +18.2 |
| mild day, flat price: J, masonry / Q, lowest 17 | -0.25 / -0.29 K | +0.41 / +0.70 K | not run |

- 18 kinds, 48 house-days, one solve each, second day: as it is, 11 cooler by 0.05 K or more and 15 warmer; band held, 0 cooler and 41 warmer.
- The new objective changes nothing here: with its switches off the moves are the same (median difference 0.003 K, 24 house-days). The line is in
  v12.0.0, so a home that raised its day temperature has this today.
- The thermostat on top gives the same plan to the bit in 12 of 12 cells: it acts on a wish, not on the stored day temperature. A lasting wish for
  22 warms A by 1.4 K for +88 % on the first day: a jump, not a slider.

**2. What holds it back? The pull to the target, through its own scale.** The objective adds `((room - target) / band)^2`, `band = target - lowest`
(`_solve_objectives`). A higher target widens the band, so for a room low in its band the pull gets weaker. By the product's own `comfort_terms`,
0.1 K more at 19.5 °C is worth 0.87 SEK a day at target 21 and 0.65 at 22; it turns at about 20.2 °C. House A, cold steep day, second day:

| day temperature | 19 | 20 | 21 | 22 | 23 |
|---|---|---|---|---|---|
| room as it is, °C | 19.26 | 19.53 | 19.44 | 19.35 | 19.31 |
| room, band held | 19.28 | 19.34 | 19.44 | 19.65 | 19.92 |

The formula foretold the sign in 39 of the 44 one-zone cells that moved 0.04 K or more (22 went each way, so guessing gives 22). Against the pull
stands energy: in A the degree costs 24.3 SEK more on the first day; the pull gives back 3.7 and the heat left at the end 1.7.

**3. Smallest change.** Count the band from the shipped day temperature, not from the one being set: on the day's steps
`np.maximum(21.0 - temp_min_bounds, 1.0)` (`one-line.patch`, throwaway). The lowest temperature keeps its share, which is what the comment there wants.
At 21 the plan is the same to the bit (8 of 8 cells, one and two zones). At 22 all six cells tried are warmer (+0.03 to +0.81 K), at 20 all cooler
(-0.09 to -0.87 K); before, three of the six went the wrong way both up and down. `min(target, 21)` is not enough: 20 would still warm A.

**4. Who owns it? Nobody.** The draft of R13-SEAM-OBJECTIVE leaves the pull alone and files #4451 as help text only, by the owner's ruling of 30 December
("clearer help text suffices"). Whether that was meant for a setting that acts backwards is the owner's to say. If the line may change: one commit in
R13-SEAM-OBJECTIVE, where plans move once; this group then keeps its place, size S. If not: no slider, "coldest allowed" already moves the room.
R13-THERMOSTAT is needed before this group only for shared files (`whatif.py`, the card), not for the effect.

**5. What is a degree then worth?** Band held, median: +0.13 K on a cold steep day, +0.22 cold and flat, +0.40 mild and steep, +0.45 mild and flat, for
+1 to +4 % a day. Nothing where the pump already runs flat out (J, N on the cold day) or in D and G on that day. So the page must show the room's own
move, never "+1". If a degree is to mean a degree, the lowest must follow: +0.7 to +1.0 K for +16 to +31 % once settled (fourth day; A, B, C, H).

**6. Ready positions.** The page counts them from the home's day temperature. If they follow the slider, pressing one after moving it lifts the
whole band: the table's last column, not the slider's own. Count them from the stored day temperature.

**7. Money.** Today's Plan tab prices this degree by a thermostat's day: +2.0 SEK a day in A, where the plan spends 1.0 less in a cooler room. So the carry
on `price_tiles.monthly_deltas` is real: take the figure from the second solved day, as the page does.

## First failing tests

1. No solve: for rooms from 19 to 22 °C the pull's slope does not fall when the target goes from 21 to 22. Fails today from 19 to 20 (`slope.py`).
2. House A, cold steep day, settled start, mean of five targets 0.01 K apart: 22 at least 0.05 K warmer than 21, and 20 no warmer. Fails today. G: not cooler.
3. Null: at 21 the same plan to the bit, one and two zones.
4. The page states the room's own move and the second day's money for one degree.

## Traps

- One pair of solves proves nothing under 0.07 K. Start from a settled house: the first day still carries the start at 21 °C.
- The comfort terms carry no step length, so half-hour steps halve the pull. C, one degree more: +0.14 K in quarter-hours, -0.15 in half-hours, +0.14 in
  half-hours at double strictness. `r13_objective/kinds.py` plans in half-hours; the product does not.
- Away sets target and lowest to 16; counted from 21 its band goes from 1 to 5. `away_setback` is the one golden scenario with another day temperature.
- Read, not measured: day and lowest raised together are refused above +1 (`night_below_limit`); a weekend day temperature or a zone group's own figure
  overrides the slider on those days and in those rooms.
- A tank without a valve changes no plan: kinds O and P equal A and G and are not counted.

**Wrong later if** the pull gets another form, weight (0.025) or shipped strictness (5). Then run `slope.py` and `wander.py` again; `day.py` says how.

Left: the owner's word on question 4; `wander.py` on the objective's final head; not run: a dearer price day, the full suite with the changed line, heavy houses E F I beyond one cold day (I unfinished).
