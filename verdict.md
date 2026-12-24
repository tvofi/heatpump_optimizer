Fix review: merge 30cde02f13c369a2010beb66088bdfcd19b420cf

pending-ci: gate

This answers my block on ab8f1d389fc6 (one comment sentence of 66 words). The one commit on top changes only that comment in `tests/features_plan.py`: it is now three sentences of 40, 18 and 14 words, where the ratchet allows 40, and they say what the code does. Nothing blocks on code, tests or harness.

This head holds #4845, which is on main. It does not hold #4908; a trial merge with #4908's da253ec1f38a and with main b3809bfe1ab7 has no conflict.

## What stands from ab8f1d389fc6

- The block on b0c9bc5c1207 is answered. dd31311c31 names `raw_precipitation`, `raw_solar_radiation` and `grid_fee` as fields the kept what-if half never reads, and the code agrees: `ForecastArrays.series()` passes none of the three to a solve. 2aa0c6d025 gives the test house a fee, so that row can fail.
- The 12 pins added there match the artifacts of the pin run at b0c9bc5c1207.

## What must be green before the merge

- `tests/features_plan.py`, the check for #4479. My own runs of it were cut by load; the author reports it green with 360 rows.
- `tests/doc_claims.py`, which runs the comment ratchet. I counted the words; my runs of the ratchet were cut by load too.

At ab8f1d389fc6 neither had finished on GitHub when I looked.

## Not run by me

The suites, the closures, the mutants and the gate. The pull request does not hold this head yet.
