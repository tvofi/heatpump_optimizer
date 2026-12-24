Fix review: blocked 40dc2bb2a75bdb5d64b96624dd92ce49a436ee55 last-command-overrun: with an interval over 30 minutes, the last command of every experiment stands for the whole configured interval

pending-ci: gate

Read against the design at c057a1ae2dd0 and the batch head it stacks on, 324ee832aae8.

## The finding that blocks

`SystemIdentification.step` ends a probe or a sweep in the call that returns its last command. `_schedule_next_cycle` runs after that call, reads the ended phase and asks for the configured interval. So the last command does not stand half an hour like the others.

A real coordinator driven through a probe at 120 minutes (`ev/sylive.py 120 probe`), cheap hours to 06:00:

| commands at the pump's maximum, 5 kW | hours sized | hours run |
|---|---|---|
| this head: 00:30, 01:00, 01:30, and 02:00 until **04:00** | 2.0 | **3.5** |
| the base: 03:00 until 05:00 | 2.0 | 2.0 |

`ev/sylast.py` gives the same for every kind; at 60 minutes the probe runs 2.5 h, and at 30 minutes nothing is wrong. What follows from it:

- **It passes the comfort bound the probe was sized for.** At 12 kW of heat and -2 C outdoors, on the default house, the sized probe peaks at 0.50 K under a bound of 0.8 K; run for 3.5 h it peaks at 1.09 K (`ev/syexc.py`). The base did not do this at 60 or 120 minutes, so this is new with the change.
- **It can leave the cheap night.** A probe that ends at 05:00 by the plan runs to 06:30. That is what section F of the design was added to prevent.
- **A sweep's top level** stands 120 minutes instead of 30, and **a fit's last relax command**, 0 kW, holds the pump off for 3.5 h instead of 2 h.
- The published result still says "ran 2.0 h", and `docs/how-it-works.md` and the body say a probe ends in the cheap night.

The checks do not catch it. `_xi_run` records the interval that follows each command and says in a comment that the last one is left to the configured interval, but `_xi_probe` works out the end from the first gap (`out[1][0] - out[0][0]`) instead. `_xi_level_minutes` measures from level to level and leaves the last level out.

Repair, small: the interval in force is the experiment's for as long as one of its commands stands, so also in the cycle whose `step` returned the last one. Then the configured interval from the next cycle. In the checks, take the end of a probe and of a sweep's last level from the recorded interval, at 60, 90 and 120 minutes; they fail on this head.

## What I tried and could not break

- **The joint fit**, my own simulation of 60 winter days with dark hours only, refused intervals and steady noise, on the base and on this head (`ev/sysim2.py`, four seeds a cell, mean absolute error of the heat loss): at 30 minutes 0.186 to 0.025, with 30 % of intervals refused 0.185 to 0.051, with 60 % refused 0.225 to 0.082, readings rounded to 0.1 C 0.123 to 0.030, at 10 minutes 0.264 to 0.161, at 120 minutes 0.091 to 0.054. Without noise it is exact.
- An interval with no neighbour just before it goes to the older fold even once the joint fit is open, 3 to 18 % of the samples. Skipping those instead changes the bias by under 0.01, so it does no harm.
- An hour that turns dark late in the season (`ev/sysim3.py`): its gains start from few samples, and the error is still half the base's.
- The stored sensor ids of an older store lack the two wood tank sensors; an absent id empties nothing. The leaf `flow_bias/coupling` is the key the store writes.
- The outage gap, the settling tail and the cut-off's end each take the interval the design gives them. The design's two searches for further fixed limits, run again on this head, find none it does not name.

## Notes

- Note: with calm weather and noisy readings the fit errs low where the base erred high, up to -0.25 at 10 minutes. The error is smaller than the base's in every such cell, and the body names the calm rows. Carry: #4750
- Note: not run by me: the whole suites, `tests/structure.py`, the mutation sites and the finders' own harnesses. Carry: dismissed: owed by the cloud test, see `pending-ci`
