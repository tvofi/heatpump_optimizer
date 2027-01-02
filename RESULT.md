Fix review: merge 27852e18712c4f2e0e40818a3e94bd0d82678026

R13-HONEST-SAVING, delta from 1e42f8dc956b. Both blocking findings are cured. One narrow note with a tested one-line cure: take it in the join.

## The two findings, both ends
- **Two floors: cured.** In 8 two-floor houses I worked out each floor by hand: the settled share equals mine to 4 decimals (`floors.py`; the lower floor alone before). Over 10 days "Cooler rooms" goes from 17.14 to 64.69 and "Less electricity" from 195.40 to 147.85; the saving stays 660.23. With the old code put back, the two named checks in `features.py` go red.
- **Peak by the clock: cured as found.** October with one reading of 9 kW dated 20 November: November 9.0 before, 2.0 now. Old code put back: the named check goes red. `clock.py`, 300 drawn streams against a bill of my own (one peak, mean of three days, two-hour window, night hours at half; 25-hour and 23-hour day, a day off, restarts): a right clock is exact. One reading dated ahead: at most 3.9 before, 0.39 now (the window it cuts in two).

## Is the saving ever shown too high?
No: at most 0.01, which is rounding, in 108 drawn months (`days.py`: both clock-change days, one or six days off, restarts) and in 6 solved houses (hot water or none, flat price, peak fee, sun, two floors). The peak fee is no part of it. Unknown shows as unknown: under 24 hours settled there is no row; wood without a price gives no saving and no parts. Faults of the total on main stay as the last review carried them.

## Notes
- **A reading dated BACK into last month drops that month's peaks dated after it** (`tariff.py`, `observe`): October's fee 300 becomes 50; 300 at 1e42f8dc956b, 50 on main. The printed receipt is wrong only if the reading falls between the month change and the first settlement after it (`back.py`), so no block. Cure: `cure.diff`, filter only when the month moves forward; both directions and the section's checks then pass. Add a check with a reading dated before the peaks. Carry: R13-HONEST-SAVING
- Test pins still being recorded by the builder. Carry: dismissed: named in the brief as no block

## Null control
50 houses, base 15423b9ab7, 1e42f8dc956b and head: plans and every other settled reading identical; only the comfort share of the 15 two-floor houses moves.

## The join with main 463533c559bf: four files, not three (tried; the joined card passes `card.mjs`)
- Card file, six hunks, one per language: main removed the 25 `setup.assistant_*` lines. Keep them out, keep only the branch's 10 `savings.part*` lines.
- `features_model.py` and `features_plan.py`, at the end: two new sections each (main's #5184, the branch's). Keep both whole, main's first.
- `docs/dashboard-card.md`, narrow dialog: take main's text; the branch only joined two sentences there. The joined text stays under the D6 cap (largest seat 4423 of 4500).

## Whole at the head, all exit 0
entities 3533, features 6456, features_surface 1496, features_model 1230, features_plan 716, doc_claims 493, structure passed, card.mjs and card_browser all passed, card_drift 50 moved and claimed, 1 identical.
