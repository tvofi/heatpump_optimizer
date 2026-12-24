Fix review: blocked c8e5df6546969722098220d72cf06db9475867ad other: tests/features_cycle.py holds this part's new span away from its home seam, so the features freeze refuses it and tests/entities.py is red by this diff

R12-NZONE-LEARNER part 2, base batch C 4cc3d7f1. The production code raises no block. One move of a test span and a full look at the delta remain.

## Block

`python3 dev/audit/harnesses/features_freeze.py --check` at this head prints three refusals. Two are the base's (modes-F, scenario_savings). The third is new: the span "R12-NZONE-LEARNER: zone groups learn their level and their shares on the coordinator's own cycle" stands in `tests/features_cycle.py`, and its home by the rule is `tests/features_surface.py`. `tests/entities.py` runs that check; the probe `ciproxy/job-nzone-joins-entities` (7e426454) shows it red on the join with batch D too. Cure: move the span. A `seam_pins` entry is a raise under `budget-raise-gate` and is not the cure. The body's list of reds names the census alone and needs this one until it is cured.

## Measured, with my own scripts (`ev/`)

- **Houses without groups are unchanged** (`own.py same`): one zone, two floors, two floors with a lower thermometer, and the same with gains and sun learned, each at 30 and 10 minutes a cycle for 1.5 days over a plant of my own. The level, the ratio, the counts and the state of every cycle have the same bits on base and head in all eight runs.
- **The re-anchor law** (`law.py`): 120000 draws of one zone and two, 19179 below the gate and 21364 with a reset: the same bits on base and head.
- **Groups learn** (`own.py groups`): four groups unlike in mass, loss, share and emitter, over a plant that takes nothing from the model (Euler, one minute). Six days, two seeds:

| House | Worst ratio error | Level error |
|---|---|---|
| Configured right | 0.015 | 0.004 |
| Ratios 0.7, 1.4, 1.0 | 0.026 | 0.006 |
| The same, 10-minute cycles, 4 days | 0.085 | 0.009 |
| The same, each calling report one cycle late | 0.047 | 0.000 |
| The same, own thermostats, first group 2.5 K warmer | 0.012 | 0.006 |

- **Controls** (`controls.py`, 4 days): heat split as configured, 0.45 wrong; the slabs not carried, 0.65 wrong; as built, 0.027.
- **A thermometer that does not read**: its group and the neighbour stay at 1.0 with no sample, the third learns, and the level takes the whole house's loss within 1 %.
- `tests/structure.py` passes; `tests/features_cycle.py`, 44 checks pass.

## Read

- Both new census rows. `GroupWatch.observe` records one cycle and folds nothing. `_space_interval` draws through the meter's slab split.
- The re-anchoring, the void, the load and save of `zone_loss_*`, a group added, removed or first in the list changed; the carry through intervals no learner takes; the freeze gates, which are the lower floor's.
- The tests changed in `tests/features.py`: adapters to the moved names, no check weaker.

## Notes

- `_space_interval`'s census reason says "None without a usable reading". With `planned=True` it returns the commanded draw; that interval reaches the slab carry alone, never a learner. Half a sentence more.
- Where the whole level is configured wrong as well (1.25, ratios off), the split comes in slowly: ratios 0.09 off after six days and 0.045 after sixteen, the level 0.07 and 0.035, while the house's total loss is right. It is the step size the base has, not a fault.

## Not run

`tests/entities.py` whole at this head, the join with batch D, the architecture score, a heat counter's span, hot water, a valve and a wood tank on my own plant, and the author's 122 mutants.
