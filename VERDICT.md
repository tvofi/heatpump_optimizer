Fix review: merge 3333c94416fe86355faf3857b1c0f17bd2a96e34

bus-nonce: ae5accad4319d917da483cd2210fd142
pending-ci: gate

Carried from b1ba6677, where the verdict was signed on `probe/rev-4855-72208329`. This head adds one merge: #4907 at f57c2603, which holds #4843 at 197f4dc9 and main b669484a. #4907 has its own signed merge verdict on `probe/rev-4907-88cf46b7`.

- The merge has no hand-resolved line: only the ledger driver's output against git's automatic merge.
- 65 of 66 files carry exactly the changed lines read at b1ba6677, each compared against #4907's head it stands on (`ev/own_diff.txt`). The other is `tests/structure_budgets.json`, where all entries this change moves go down, and none is above main or #4907.
- What the verdict at b1ba6677 found stands, with its four mutants that bite on both sides' checks. They were not run again.

## Measured on this head

- `tests/features_cycle.py` 14 of 14 (`ev/features_cycle.txt`).
- Class counts at their records: `P7` 31, `N-stale-step-actuation` 26, `N-staleness` 14. `P7` came to main after b1ba6677 was read, so it was counted here for the first time.
- D5 comment units: every seat under 4500, `s7` highest at 4466.
- It merges cleanly with main 0ad00ad3 and with #4843's new head 08e01e51.

## Not run

- `tests/structure.py`, the other class counts, `tests/features_actuation.py`, `tests/features.py`, `tests/features_inputs.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/entities.py`, `tests/stress.py` and the mutation proofs, at this head. pending-ci: gate

## Findings

- Note: merge-order: this head contains #4907 and merges after it. Carry: #4907
- Note: merge-order: it conflicts with #4871 at 1d8f7cf7 in `optimizer.py`; whichever lands second merges main in. Carry: #4871
- Note: merge-order: it conflicts with plant-shape-f-p2 at 5d8cfe4d in `tests/features_model.py`; whichever lands second merges main in. Carry: R12-SEAM-plant-shape-F
