INCOMPLETE

Head 820242c65b, base a5b4956115, `tests/features.py`. Base: ALL 6440 checks pass. Head, carried past its crashes: 19 of 6416 checks fail and 22 statements crash.

PRODUCT, worst first (repairs in product.diff, applies to the head):
1. `ledger.py:92` REFERENCE_BASIS stays 6 although the booked reference moved.
2. `zone_physics.py:143` `_worst_substep_rate`: the sub-step count leaves out what the heated node itself loses, so the draw is not monotone (entries -0.053 and -0.153). None of 400 ordinary random houses feels it, 3 of 400 extreme ones do.
3. `zone_physics.py:766` `_prepared_plant`: params changed in place compare equal to themselves, so the model keeps walking the old house. No production writer changes params in place; many tests do.

Everything else judged TEST so far; the whole run with both diffs is under way.
