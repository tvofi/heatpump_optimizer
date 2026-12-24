Fix review: merge 942d87c72a96f3890d9016102cd230b01aa3ccf8

pending-ci: gate

A delta from b847a99ac231, which `probe/pre-4845-b847a99a` gave merge. It holds for this exact commit; the pull request itself still stands at 24a62a5fe6aa. Nothing blocks on code, tests or harness.

## The delta is one merge of main 9e8d9ab5f87b

- One hand resolution, `tests/features_inputs.py`: both sides added a section at the same place. Only the three conflict markers are gone; both sections are kept whole. Everything else is what git and the repository's merge drivers give.
- The pull request's own added and removed lines are the reviewed ones in all 84 files. The one difference is `class_excess_loc`, 16320 for 16321, because main went down by one.
- Checks counted: `features_inputs.py` 196 and `features_model.py` 333, each both sides' additions over the common ancestor.
- `strings.json` and the six translations parse.

## Where the two sides meet

Both changed `coordinator.py`. Main's hunks are the factory reset and the fuse advisor's stored state; this pull request's are the heat and hot-water booking. They share no function, and main's hunks call none of the functions whose signatures this pull request changes.

## Budgets

`tests/structure.py` at this head: passed. Against main: `class_excess_loc` 16320 (16325), `module_excess_loc` 21465 (21469), `seam_cut_total` 411 (412). No value rises. `class_ratchet.json` equals main's.

#4870 reached main after this merge and added classes to `class_ratchet.json`. This head merges into main d46b45d39808 without a conflict; I have not measured those classes on that tree.

Not run at this head: `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_dhw.py`, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the mutants and the gate. The earlier verdict ran the first four and its mutants at b847a99ac231.

## Notes

- Note: the earlier verdict's notes stand unchanged. Carry: dismissed: already carried by the verdict on b847a99ac231
