Fix review: merge dba91e161cc472ff6facc03a0b9c72c77ed44413

pending-ci: gate

Delta review of 2d9479b7..dba91e16: one merge of 2d9479b7 (`probe/pre-nzone-schema-2d9479b7-local`, merge) with c93e0369, the head of R12-EVAL-REGRET-INSTALLS (`probe/pre-regret-installs-c93e0369-local`, reviewed by the other seat; not read again here). Both verdicts stand for everything unchanged.

## The merge

- No hand edit: made again from the two parents, git and the repository's merge drivers give the same tree, byte for byte.
- Ten files are changed by both sides. Each side's own changed lines are the same after the merge in every file but `tests/structure_budgets.json`, where `class_excess_loc` is 16157: c93e0369's 16159 less this group's 2.
- The two repairs of 2d9479b7 hold on the merged tree: the mapping-read census passes (`ev/census.txt`) and `python3 tests/closure.py no-copies` exits 0.
- An entry without zone groups still parses to none, and a refused list to none.
- No conflict with main 29be5a78, 0437a8e4 or 1a9285d3.

## Not run

- `tests/structure.py` passes by the opener's word; I did not run it. `tests/features_inputs.py`, `tests/entities.py` whole, golden, the closures and every mutant are not run on this tree. pending-ci: gate

## Findings

- Note: merge order: this head contains #4845, #4880, #4879 and R12-EVAL-REGRET-INSTALLS and lands after them. Carry: #4845
- Note: the body must name this head and what it is stacked on. Carry: R12-NZONE-SCHEMA
