INCOMPLETE. Your second decision is built and pushed. It holds every rule for pumps that stop 2 K or more over the set-point. It does not hold "at most one more start" for every 0.5 K pump, so I stop and send the cells, as you asked.

Head: `41b382a9e6096fb4925307471daa90dc25d3ee6d` on `handoff-wip/r13-hotfix-setpoint-climb`.

## The grid, hysteresis not read, lift 0.5 K over the true start hysteresis: all 9216 cells, two hours each, against the merge base

| | stops at 2, 4 or 8 K (6912 cells) | stops at 0.5 K (2304 cells) |
|---|---|---|
| more energy (over 0.05 kWh) | 0 | 120, worst +2.30 kWh |
| one more start | 0 | 821 |
| two or more more starts | 0 | 106, worst +8 |
| written at the ceiling where the merge base is not | 0 | 20 |
| energy in all, here against merge base | 27538 against 30570 kWh | 9665 against 10093 kWh |

Worst cells (all at 0.5 K; energy in kWh, starts, highest set-point):
- energy and ceiling: step 1, sensor 0.1, offset 0, minimum 0.5, plan 0 or 0.5, after heating: 4.99 kWh and 55 against 2.70 and 45.
- starts: step 1, sensor 0.1, offset 1.0 or 1.4, minimum 0.5 or 1, plan 3, after heating: 8 against 0.

`cells-over.tsv` lists the 106.

**Where those stops come from.** In each of the 106 the one bit is set. Of their 508 stops, 42 come before the stop that set it and 466 are that stop or later ones, when the law already writes the merge base's values. The released law has two courses on such a pump: it climbs without a stop, or it starts and stops. One stop moves the pump from the first to the second. So any law that may stop such a pump once can do this, whatever its depth.

## The reporting house (1 K step and sensors, stop at 5 K, no entity, lift 5, plan 0.5 kW, load 8 kW)

| sensor offset | this head, 1 h | merge base, 1 h | v11.3.2, 1 h | this head, 3 h | merge base, 3 h |
|---|---|---|---|---|---|
| 0 | 0.72 kWh | 1.75 | 3.33 | 1.98 kWh | 5.70 |
| 0.8 K | 1.24 kWh | 3.68 | 3.76 | 2.52 kWh | 8.37 |

No starts in any. On this plant v11.3.2 climbs too, unlike the 0.89 to 0.93 in the issue.
The set-point is written 53 to 59 times an hour there (merge base 0 to 4, or 53 on a 0.1 K step).

## What I ask

1. **Accept it (my recommendation).** `docs/configuration.md` says that a pump which stops less than 1 K over its set-point can stop once more a day without the entity. I would add that the released law may then cycle, and that setting the entity avoids it: with the hysteresis read, 250 sampled cells break no rule (the full grid is running).
2. Ask for the entity: merge base's values without it. That leaves the reporting house unrepaired.
3. A depth under 0.5 K without the entity. No tight pump stops, but a whole-degree step can rarely express it, so the reporting house keeps most of its climb. Not measured.

While you decide I run the read grid, the pins and the scoped gate on this head.
