INCOMPLETE

b-text-tests-2: R12-TEXT-comments-tests, D5-k3-141 to D5-k3-168, at main 33fe6194ce6a.

1. A check that lost its force, tests/stress.py, "the live ceiling covers the measured CI ruler-vs-real expansion": it compares the live ceiling with the frozen 255.2 (244.07 x 1.0455). The floor has since gone to 352.15, so the check passes with SOLVE_RATIO_WOBBLE at 1.0 (352.15), the very case it was written to refuse. It should compare with SOLVE_BUDGET_RATIO x 817.7 / 782.11 (368.2 today). By arithmetic.
2. 20 of the 28 findings are still false at main; the true sentence for each is in PATCH.diff or PATCH-later.diff. Five are repaired already, three are long sentences only. PREP.md has the list.

Left: the long sentences in the files no branch touches, kind Y in ha_floor, two sentences of nightly_status, and the check of each patch.
