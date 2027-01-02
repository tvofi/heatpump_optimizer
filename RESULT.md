INCOMPLETE

Second reading of R13-SEAM-SOLVE-RECORD (handoff-wip/r13-solve-record-wip 7e852f6f08) and R13-ONE-ENGINE-END (handoff-wip/r13-one-engine-end-wip 1bd25d5d7f) on the step kernel (handoff-wip/r13-step-kernel-wip 696222f63b), with the speed branch (handoff-wip/r13-seam-speed-wip 10b2321257). Under way; the plan comparisons over every kind of house are still running.

So far, each from `git merge-tree --write-tree` and a throwaway tree of all four:

1. The solve record does not stand on the step kernel: its merge base with the kernel is main at 4989674191. Kernel + record conflicts in `valve_store.py` (`direct_limits`), `tests/closures.json`, `tests/structure_budgets.json`.
2. Record + engine conflicts in `emitter_learning.py`, and no side taken whole works: the record deletes `make_sample` and keeps `_exchange_matrix(params)` in `build_cycle_sample`; the engine deletes `_exchange_matrix`, and its check calls `make_sample`. Sent to both builders.
3. Record + speed conflicts in `optimizer.py` (three places) and `lockstep.py`: speed rewrote `run_in_order` and kept `_Descents`, which the record removed.
4. Engine + speed conflicts in `zone_physics.py` (`_PreparedPlant.__slots__`) and `thermal_model.py` (imports).
