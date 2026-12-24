Fix review: merge 1d8f7cf7803437ba84e21ad6212e92a7fbfd172e

pending-ci: gate

Carried from a1a4c839 (`probe/pre-4871-a1a4c839-local`) to the live head: one merge of main 9f4fa043 with no hand resolution, the merge drivers settling the claim file and `tests/closures.json`. The pull request's own changed lines are the same, but for the order of two claim lines of main's. Below, "this head" means a1a4c839.

Delta review of da424242..a1a4c839. da424242 has the tree of 93198170, whose verdict (`probe/pre-4871-93198170-local`) stands for everything unchanged: no production line of the pull request differs.

## The delta

- 5c0db9c8 merges main 7fb57fa3 (with #4872). The one conflict is in `tests/features_plan.py`: both sides appended a block at the end of the file. The resolution keeps both blocks whole, this pull request's first, and drops only the conflict markers. The two blocks assign no `_r12` name in common, and the file compiles.
- The pull request's own changed lines are the same as before in every file but two (`ev/owndiff.txt`): the budgets and the scopes file.
- Budgets: the merge driver added both deltas. `class_excess_loc` is 16247 against main's 16306, `module_excess_loc` 21425 against 21452. Neither is above main.
- a1a4c839 changes `dev/audit/config/scopes.json` alone. The whole file is byte-identical to the one #4843 carries at 69b4891c, so either can merge first.
- It merges with current main 9f4fa043 without a conflict; the merge drivers settle `tests/closures.json` and the claim file by themselves.

## Not run

- `tests/features_plan.py`, `tests/optimality.py` and every other suite at this head: too heavy for this machine. The appended blocks now run in one process, so `tests/features_plan.py` is the run that matters most. pending-ci: gate
- `tests/structure.py` did not finish within 85 s here, so the merged budget figures are the driver's sums, not a measurement. pending-ci: gate

## Findings

- Note: the findings of the previous verdicts are unchanged, with their destinations #4735 and #4590. Carry: dismissed: already carried there, and no line they concern moved
