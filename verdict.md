Fix review: merge 05f751bbf42a536aced67f2193b6bb03af4b8e53
pending-ci: gate

Round 2, a delta review of 098bc64556fb3a1fefaa22ff46e531e90d71129a to 05f751bbf42a536aced67f2193b6bb03af4b8e53. The delta is 20 lines in `tests/features_model.py` and one sentence in `docs/configuration.md`. No file under `custom_components/` moves.

## The earlier block is resolved

1. `dhw_learning.py` line 310, BOOLOP: with `and` replaced by `or`, `tests/features_model.py` now fails 2 of 694 checks: "a start with the setting unchanged leaves the stored document as it was" and "a first start with an empty store writes nothing". The unchanged head passes all 694.
   Carry: dismissed: resolved at this head

The earlier notes on "Closes #4926", the documentation sentence and the solar settings are answered too: the body says "Part of #4926", names the page as not done and the solar settings as not covered, and the sentence is in `docs/configuration.md`.

## Notes, none blocking

2. Note: carry-missing: the page showing the learned value in use, and the class test over the other learned settings, stay open under #4926, but the body's forward-carry says "none".
   Carry: #4926
3. Note: stale-body: the body's row "weekly snapshot from before an edit: new setting kept" holds only for snapshots this release takes. A snapshot from an earlier release still brings the old rate back after an edit (edit to 0.9, restore: 0.3, and 0.3 at the next start). This is as before the change, so no install gets worse, but the body's limits should name it.
   Carry: #4926
4. Note: an edited tank volume still keeps the rate learned on the old tank, as before the change.
   Carry: #4926
5. Note: stale-body: the body does not give the architecture score the owner order of 25 December asks for. I measured it: dS +0.0000, NULL, from 659aa761a9 to this head. The change adds no numeric constant.
   Carry: dismissed: measured in this verdict

## What I ran at this head

| Check | Result |
|---|---|
| `tests/features_model.py` | 694 of 694 pass |
| Mutant: line 310 `and` to `or` | 2 checks fail |
| Mutant: line 310 writes the store at every start | 1 check fails |
| Mutant: the save under line 310 removed | 2 checks fail |
| Mutant: `load` ignores the edit | 7 checks fail |
| `tests/doc_claims.py`, `tests/structure.py` | pass |
| `tests/md_tables.mjs` on the changed page | 0 defects |
| Body lint | 0 errors; the red history was not read here |
| Merge with main | clean |
| First-round probes, run again | same output as in the first round |

## Combination matrix

It stands as accepted in the first round, because the production code is byte-identical to the head reviewed there. The comparison reads one number and never the kind of house. With the setting unchanged the model reads the same rate as before the change (0.3 with 300 samples in the probe) and the start writes nothing, which is the null control and is now tested. So no plan input moves for such an install, and I ran no independent-plant comparison per row. After an edit the plan uses the value the user gave, which is what #4926 asks.

Not finished: `tests/entities.py` reached my 25-minute limit in this box with no summary line. Its output holds 3,334 ok lines, and FAIL lines from the named arms a3 to a13 and hb, whose values (a sensor named `sensor.x`, a token `secret-token`) read as planted controls; I did not confirm that for each one. The gate must settle it. The delta adds no file.

Not run: the gate, the full mutation table, `tests/golden.py`, the typing check, a real Home Assistant. No check runs exist at this head yet.
