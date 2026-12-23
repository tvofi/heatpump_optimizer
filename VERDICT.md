Fix review: merge 3e44afd799e948c29efa20a7ebd4e6bf3b013cea

bus-nonce: e480b74727676a984f75d2e48a85d0be

Second review, a delta from the merge verdict at a3eadba0e68d839495e7eaaa19d39dfd0843f6ac (`probe/pre-harn-d2-m5-a3eadba0`). Another reviewer wrote that verdict and ran its ten cells and mutants. I read it; apart from the one cell below I re-ran none of its measurements.

## What changed since the reviewed head

Two commits, and nothing of the branch's own:

- e2088d504488 merges main at d5d04e266d5a. Main had also changed `tests/closures.json` and `tools/audit/enumerate.py`; both combined without a hand edit, and the merge's combined diff is empty.
- 3e44afd799e9 adds one line, the delivery row `dev/programme/delivery/4882.md`, and touches no other file.

How I compared the branch's own diff: I took `git diff <merge base with main> <head>` at each head (bases a8912b46825f and d5d04e266d5a), left out `dev/programme/delivery`, and hashed every added and removed line. Both give 737 lines with the same hash (`ev/compare.txt`).

## The harness on the merged tree

The merge brought in changes to `custom_components/`, which this harness drives, so I ran one of its ten cells at this head (two_tank_4way x floor). It passes: `identity_failures=0`, `cal=1.000658`, the baseline figure in the body (`ev/one_cell.txt`). `d2-identities --emitter-configs` prints the body's mapping (`ev/emitter.txt`).

## Live checks

- The code run at this head (51372477437) concluded success, and so did its `gate`, `tests / closures`, `tests / mutation`, all four `tests / fast` shards, `governance / policy-docs` and `governance / instrument-self-tests` (`ev/checks.txt`). This settles the earlier verdict's `pending-ci: gate`.
- One earlier `gate`, on the body-edit run 51380117906, reads failure. Its log says only that the code run was "still being judged; their gate decides". That run then passed, so it is a deferral and not a finding. A third body-edit run was cancelled.
- The head merges cleanly with main at ed93672c0413.

## Not run

- The other nine cells at this head, the mutants, and any test script. `enumerate.py --self-test` did not finish within my time limit on a loaded machine; I name no result for it.

## Notes

- Note: the first review's three harness notes (`err_plan_space` reads nothing from the coordinator, no combi cell in the grid, `pending` built by the harness) stand; no line they concern changed. Carry: dismissed: each was dismissed there with its reason
- Note: the body's `## Red checks` does not name the deferred `gate` on the body-edit run. Carry: dismissed: a deferral, settled by the code run's green gate
