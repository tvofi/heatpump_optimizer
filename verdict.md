Fix review: merge eb4b1b79e3d72e3a8eabb55c15faff223f73261f
pending-ci: gate

The card batch, delta over 465dacbe4cae704274de1877fcc5067626e21b25, whose verdict stands for everything it judged. It lands after batch C: this history contains 45ac0e077e73bd0add8dd58543e7636a575f5288, the batch C head with the repaired integration lookup. The verdict at 89353a42082ee0e147c8254abe4f62db3a9b188d is replaced by this one: since then two merges of batch C, and the batch's own lines, ledger rows included, are unchanged.

## The delta

- Three merges bring batch C and main. The batch's own change against batch C, ledger rows apart, is the reviewed one line for line; what is gone from the comparison is release 11.0.8, which now lies in the base.
- One commit of its own, b3fc88a8: one check in `tests/block_duty.py` and one ledger row that names it. The check reads the real attribute of the optimizer's switch: the mode and the last solve's status, and nothing before the first refresh. No product code changes.

## Measured at 89353a42082ee0e147c8254abe4f62db3a9b188d, and carried

Since then only `scenario_offer.py` and `tests/features_surface.py` changed, both by batch C; the switch and its check did not.

- `tests/block_duty.py`: 286 of 286.
- With the guard off (`if False:` in `OptimizerEnableSwitch.extra_state_attributes`): 1 of 286 fails, the new check by name. So the row ce3645d2 names a script that kills it.

## Combination matrix

No production line changes in the delta, so no plan, actuator write or drawing can move in any row. The matrix of the verdict at 465dacbe carries.

## Not run here

- `tests/entities.py`, `tests/mutation_table.py`, `tests/card.mjs` at this head, and the gate. The author reported the mutation table clean against main 771c3df7 at the head before.
