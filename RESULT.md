Fix review: blocked ad52e4eac46d552367e43d6f1be98c066fa14075 metric-gamed: module_excess_loc: the fall from 16678 to 16677 is one deleted blank line

# review-r13-ha-deps-pr3 (early result, more follows)

`config_flow.py` loses one of the two blank lines before `class _ShowFormParent`. With that line back, `tests/structure.py` reads `module_excess_loc` 16678, the old budget; the rest of the change moves it by 0. Fix: put the line back and restore 16678 and the old `recorded_at` in `tests/structure_budgets.json`.
Carry: r13-ha-deps

So far nothing else blocks: no behaviour change found at 2025.6.0 or 2026.12.4, and mypy gives 0 errors from the new lock in a fresh environment. `tests/entities.py` is still running.
