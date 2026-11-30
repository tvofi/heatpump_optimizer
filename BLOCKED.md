# fixer-r11-arbiter-plant: BLOCKED

Question: R11-ARBITER-PLANT is already built in pull request #3973 (head fix/R11-ARBITER-PLANT 65ee3a7b1e), with `Fix review: merge 65ee3a7b1e` and an approving review at that head (2026-11-29T23:34Z). This dispatch (dispatch/fixer-r11-arbiter-plant 553d83830c, lowercase topic, 2026-11-30T00:37Z) asks for the same group again from origin/main da9dee363d. Is it a duplicate of the uppercase dispatch dafbac1c67 that should be dropped, with #3973 going to the merge train, or is a second build wanted? If so, what should it change relative to #3973?

Measured at origin/main da9dee363d:
- `tests/plants.py` is not on main, and #3973 is not merged.
- `git merge-tree --write-tree origin/main 65ee3a7b1e` exits 0, so #3973 still merges cleanly.

No code was written and nothing else was pushed.
