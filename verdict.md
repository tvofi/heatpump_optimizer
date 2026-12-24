Fix review: merge 931981700fe94661e9c61825df1ec35d701e3d42

pending-ci: gate

Delta review of 8e179510..93198170. The verdict at 8e179510 (`probe/pre-4871-8e179510`, another review seat's) stands for everything unchanged: no production line of the pull request differs.

## The delta

- 4f6f6898 merges main d46b45d3 exactly as git and the merge drivers do. The pull request's own changed lines are the same in 33 files. The other three are `tests/optimality.py` (below), one claim line that moved within `claimed_drift.txt`, and the budgets.
- Budgets: `class_excess_loc` 16266 against main's 16325, `module_excess_loc` 21442 against 21469, `in_function_copies` 8 against 10. None is above main.
- 93198170 changes `tests/optimality.py` alone.

## The repair

- Cause, as the author states it: scipy stops L-BFGS-B at 15000 evaluations. The batched run spends one per gradient, the test's control 97, so the control was cut at gradient 155 while the batched run went on and converged. The red check compared a cut descent with a finished one.
- Production passes no `maxfun`, so the default is in force there. The solver has one call site for the minimiser, and the control wraps that one.
- I cut the new context manager out of the file and drove it on a small 96-variable problem (`ev/control_toy.txt`). Without it the control stops at 15035 evaluations, the number the body gives. With it the descent converges and no cut is reported. With the cap set to 100 the cut is reported, so the new check can fail. Both patched functions are restored afterwards.
- No tolerance changed and no check was removed. Four checks are added, one per solve.

## Not run

- `tests/optimality.py` itself: too heavy for this machine. The author reports it green at this head, and the check red again when the control's budget is put back or the batched gradient is scaled by 1 + 1e-6. pending-ci: gate
- Every other suite at this head. The previous verdict's runs were on 8e179510.

## Findings

- Note: the previous verdict's findings are unchanged at this head, with their destinations #4735 and #4590. Carry: dismissed: already carried there, and no line they concern moved
- Note: under SkylakeX the drift step stays red on two fixtures, as the body discloses. Carry: dismissed: disclosed in the body as an open question
