`async_set_mode` waited for Off's restore of the pump's switch, set-points and frequency before it set the mode. A mode chosen during that wait was set at once and then overwritten by Off when the older call resumed, in the store too: the optimizer stayed Off although another mode was chosen last. The mode is now set before the wait, and the restore is still told the mode it leaves. It can happen on a house with something to restore, through the `set_mode` action or two of the climate card, the switch and that action together.

The change is `coordinator.py` `async_set_mode` and two checks in `tests/features_actuation.py`. Leaves #4751 open.

## Head

ab997709dd1fe8b33223c3092734f4e1debccb07

## Mutation proof

The review ran four mutants and each failed by name: the old order, the restore told the new mode, the mode set again after the wait, and Off written again after the wait. With the old order the builder reads 1 of 742 checks of `python3 tests/features_actuation.py` red: "Auto chosen while the switch still answers an Off's restore stays the mode".

## Null control

A switch that answers at once loses no choice, with the old order and with the new one. The check for it is green both ways.

The review drove all 125 combinations of start mode and two choices with a slow device and two things to restore: on the unmodified tree the wrong mode stays in force and in the store in 16 and the boost mark is wrong in 1, with the commit 0 of both. With a device that answers at once both trees read 0. Its harness is not part of this diff.

## Figures

- features_actuation, 742 checks pass, the review's run of this commit alone on main: `python3 tests/features_actuation.py`
- features_cycle, 105 checks pass, same run: `python3 tests/features_cycle.py`
- no structure budget raised, same tree: `python3 tests/structure.py`

Not run for this commit alone: the scoped gate, `tools/pr/prepr.sh`, the mutation table, and any CI. No real heat pump or Home Assistant was used.

## Architecture score

dS +0.0000: no metric rises.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
