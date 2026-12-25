Fix review: merge 89353a42082ee0e147c8254abe4f62db3a9b188d
pending-ci: gate

The card batch, delta over 465dacbe4cae704274de1877fcc5067626e21b25, whose verdict stands for everything it judged. It lands after batch C: this history contains f53f834f1dd2632ce455daafde838ee23ddaa481.

## The delta

- Three merges bring batch C and main. The batch's own change against batch C, ledger rows apart, is the reviewed one line for line; what is gone from the comparison is release 11.0.8, which now lies in the base.
- One commit of its own, b3fc88a8: one check in `tests/block_duty.py` and one ledger row that names it. The check reads the real attribute of the optimizer's switch: the mode and the last solve's status, and nothing before the first refresh. No product code changes.

## Measured at this head

- `tests/block_duty.py`: 286 of 286.
- With the guard off (`if False:` in `OptimizerEnableSwitch.extra_state_attributes`): 1 of 286 fails, the new check by name. So the row ce3645d2 names a script that kills it.

## Combination matrix

No production line changes in the delta, so no plan, actuator write or drawing can move in any row. The matrix of the verdict at 465dacbe carries.

## Not run here

- `tests/entities.py`, `tests/mutation_table.py`, `tests/card.mjs` at this head, and the gate. The author reports the mutation table clean against main 771c3df7.
