Fix review: blocked 480e901951b0920d7796a73ccb9d4f22cf4e4fdd ci-red: the head is RED at classify (gate, from governance / policy-docs machinery_ratchet target nonproduction_merges, which fails identically at origin/main); the diff itself passes every check below

bus-nonce: ce92dad2ebad29cedf773b8922138a32

## Block

- C8: a head still red takes no merge verdict. `merge_train.py classify 480e901951b0920d7796a73ccb9d4f22cf4e4fdd --pr 4010` prints `RED 480e901951b0920d7796a73ccb9d4f22cf4e4fdd pending: none red: gate` (ev/classify_final.txt). The gate's failing input is `governance / policy-docs`: `machinery_ratchet.py --check` prints `FAIL target nonproduction_merges 454 <= 430 + band 5` at origin/main 95e30c6d40, at the base and at this head alike (ev/machinery_ratchet.txt), so this diff does not cause it. When main's ratchet is cleared (by production merges, an earned exemption, or the owner's raise), the review below carries: `review_carry.py` against a head whose own diff is unchanged.

## Evidence

- Round 1, full scope. Head reviewed: 480e901951b0920d7796a73ccb9d4f22cf4e4fdd (ev/HEAD.txt). The body measured 222d91198a; `review_carry.py 222d91198a 480e901951b0920d7796a73ccb9d4f22cf4e4fdd` prints CARRY (only a main merge and the delivery row lie between them).
- Merge with main: `git merge-tree --write-tree origin/main 480e901951b0920d7796a73ccb9d4f22cf4e4fdd` rc=0, no conflict (ev/merge_tree.txt).
- Roles drift: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Figures re-derived at the head (ev/head_*.txt), all equal to the body: recorded ratio 1.634..2.959 (median 2.712), above 1.5 on 96 of 96, spread 6.93, min-ratio 3.170, round apart on 96; recorded_flat ratio 1.000, spread 0.00, within 0.2 on 96, round apart on 0; recorded_spread2 ratio -29.478..97.680 (median -3.279), above 1.5 on 8 of 96, min-ratio -2.709, spread 13.87; peaks 2.104..3.128 (median 2.759), spread 6.50. Errors 0 in each.
- Day data (ev/day_checks.txt): 24 contiguous hourly rows, min 1.1272, max 8.0599, spread 6.9327, mean 3.5737, which equal the provenance block. Every row has EUR_per_kWh*EXR within 5e-06 of SEK_per_kWh, inside EUR's 5-decimal rounding, so the SEK column is consistent with the published EUR and rate. The file was not re-fetched; this seat used no price host. The body's spread2 minimum, 3.5737 - 2*2.4465 = -1.3193, re-derives.
- Mutation (targeted; the harness is outside MUTANT_CMD's draw): M1 recorded repricing line -> `pass`: ratio 1.138..1.283, above 1.5 on 0 of 96, spread 0.46, so it is killed and matches the body. M3 `recorded_flat` unwired from the flat branch: the null reads 1.634..2.959, spread 6.93, so it is killed and the null control is live. M2 hour map shifted +1: ratio 1.550..2.970 (median 2.640) moves, but the above-1.5 predicate holds on 96 of 96. That is expected, because a one-hour-shifted recording keeps the day's spread; the range figures, not the predicate, pin hour alignment (ev/mutant_*.txt).
- Base end: at 95e30c6d40 the harness asserts PRICES in (sawtooth, flat, spread2, peaks), so the recorded series does not exist there (ev/base_series.txt). peaks at the head reproduces the body's comparison figures.
- Untouched: VERSION, manifest, RELEASE_NOTES.md and tests/golden have no diff on the branch. The diff is 3 files under dev/ with no custom_components/ line. Gate scope: `MODE: SCOPED -- 0 script(s) run, 37 scoped out`; STRUCTURE RATCHET PASSED (ev/scope_structure.txt). No claim-file change, so env_drift has nothing to compare.
- Class rule: not applicable. The PR adds one harness series and claims no defect class or seams.
- Red checks: `governance / policy-docs` is in the owed-reds set, and the body answers it under ## Red checks: the same check at origin/main is red with no diff. This seat re-measured that. `tests / nightly-status` is red but not in the owed-reds set, so it is not owed.
- Finder's harness: none named. The harness is the PR's own extension of r10_advisor_steady_bracket.py, committed in the tree.
