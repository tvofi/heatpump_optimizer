Fix review: merge e29a41435b10ac2f4ebd01133770ed630cb1550e

bus-nonce: 09a1fe99f10e201a21bba00f3f8ee493
pending-ci: gate

The change from 51500314 (verdict: `probe/pre-batch-tools-51500314-local`) to this head: one line, in `tools/audit/seat/beat_jobs_selftest.py`. The earlier verdicts stand for the rest. The head merges with main 659aa761 without a conflict.

## The line

It is the search text of the planted fault `darwin_wired_filter_dropped`. ac80e01d had rewritten the line it looks for in `beat_jobs.py`, and the plant still held the old text.

- The new text is found exactly once in `beat_jobs.py` (line 866), the old one not at all.
- The planted fault is the same as before: it drops the filter on self-tests that no workflow runs. The check it must turn red is unchanged, and it does turn red.
- No production line, no check and no other plant is touched.

The last three verdicts of this review missed it. They listed the self-test steps as owed and did not run this one.

## What the reviewer ran at this head

`beat_jobs.py --self-test` whole: 377 checks, 0 failed, and the plant is reported killed by its own check.

## Findings

None.

## Checks at this head when signed

- CodeQL: the alert on `selftest_wiring.py` is fixed at this head.
- `gate` is red only because another run at this head is still being judged; it decides nothing yet.
- `tests / nightly-status` is red. It repeats the result of the last scheduled run and does not test this change.
- Ten checks were still running, among them `governance / instrument-self-tests` and `tests / closures`.

## Still owed before the merge

- The self-test steps in `ev/owed-steps.txt`, but for the one above. The governance run at this head selects them by the same tool.
- Two steps no box had run at the last verdict: "Refuse a self-test read set the committed table misses" and "Refuse a detached self-test whose status no step read". `r12_refusal_reach.py` in full as root on Linux.
- The closures recording. The 11092 inert reads from 99585f95 stay open until it is green.
  Carry: R12-CLASS-CLOSE-GOV

## Owner approval

The three policy changes the body lists, and the code-owned workflow and `tools/ci/` files, need the owner's approving review at this head.
Carry: dismissed: a condition of the merge, not of the code
