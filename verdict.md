Fix review: merge eabe16b47c7dfb24c7064b34f9f9a1b11fdf9ef7

pending-ci: gate

Second review, the delta 5817ec64..eabe16b4: one merge of main 9e8d9ab5 (v11.0.6) and no other commit. The verdict at 5817ec64 (`probe/pre-regret-installs-5817ec64`, another review seat's) stands for the change itself.

## The delta

- The branch's own changed lines are the same in every file but `tests/structure_budgets.json`, where the merge driver added both sides' falls: `class_excess_loc` 16310, `max_class_loc` 7395, `module_excess_loc` 21466, none above either parent.
- One hunk was resolved by hand, in `dev/governance/dimensions/D15.md`. Step 8 is main's, with its `controls.cold_restarts` control. Step 9 is this branch's, with the v3 issued forecasts. Neither side's change is lost, and the file is 3321 bytes, as on main.
- Main rewrote the store's load bounds in between (#4897), and this branch adds forecast rows to that store. The domains it adds are unchanged, and the suite that writes, reloads and repairs such rows passes on the merged code (below).
- It merges with main 7fb57fa3 without a conflict.

## Run on the merge with main d46b45d3

- `tests/debug_collect.py`: 232 of 232.
- `regret_oracle.py --self-test`: 71 arms. `tests/structure.py` and `closure.py no-copies`: pass.

## Not run

- `tests/finite_boundary.py` did not finish within 300 s on this loaded machine, so it is not a pass here. The author reports 153 of 153 at this head. pending-ci: gate
- `tests/entities.py`, `tests/features.py`, the mutants and the golden drift run. pending-ci: gate

## Findings

- Note: the last verdict's notes 1 to 3 (which rows a trace cut keeps, the row size in the docs, the oracle's traceback on a malformed row) are unchanged at this head. Carry: R12-HARN-D15-INPUTS
- Note: owner-gate: the diff changes step 9 of `D15.md`, which is policy, so the pull request needs the owner's approving review or one under the mandate. Carry: dismissed: the review at the merge decides it
