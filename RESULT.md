INCOMPLETE

# brc-structure-pay: what is over its cap

The merge of a5c8231e20 on cef71798ff conflicts in `tests/features_dhw.py` and `tests/features_plan.py`, so the work is on cef71798ff alone, as the brief says. Production code merges without a conflict, so the joined tree could still be measured.

| metric | cap | merge base a5b4956115 | cef71798ff | joined with a5c8231e20 |
|---|---|---|---|---|
| class_excess_loc | 14013 | 14725 | 14013 | **14016** (+3) |
| module_excess_loc | 16693 | 17903 | 16693 | **16696** (+3) |

All other metrics are at or under their caps on both trees. cef71798ff alone passes with no room left. The +3 is one thing counted twice: `DhwPlanner._plan_dhw_cheapest_first` in `dhw_planner.py` grew by 3 lines (13 added, 10 removed) in the hot-water repair.
