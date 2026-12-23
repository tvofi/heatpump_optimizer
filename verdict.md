Fix review: merge 9d6a1e5c622b443bae9488e5c7e483a8c3714ecf

bus-nonce: 6a830b8cc8437d25a65f0aa62ffc99cb

Confirms, at the same head, the merge verdict on `probe/pre-4850-9d6a1e5c-r2`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. I re-ran none of its measurements.

## GitHub at this head

Read at 2026-12-23T21:31Z: 14 check runs succeeded, 4 failed, 8 were cancelled, 33 were skipped, and 13 of a newer run are unfinished, the test and closures jobs among them. CodeQL and `tests / mutation` are green. The first two CI runs were cancelled before any test ran, so the cloud test stands in for the test jobs. I read the logs of all four failures:

- `pr-contract`: failed closed, because no run at this head owned a finished CodeQL unit for base main after 600 s. CodeQL has since finished green. Its step that checks the body against the contract was skipped, so that check is still owed.
- `budget-raise-gate`, in both runs: "REFUSED: no decisive review by tvofi" on the four raised `rss_attrib_mb` caps. It clears with an approving review.
- `gate`: red with those two, and because no run at this head had yet judged `tests`, `codeql`, `governance`, `hassfest` or `validate`.

None is a finding against the code. The merge needs the approving review and a new, passing `pr-contract` run.

## The cloud test

Batch e62f56bbf76f, which contains this head (full mode, every script):

- Parts a, b, c, g and h: PASS.
- Parts e and i, run again as one joined part (e2): PASS, all 135 gated steps plus launch and unread. This replaces their two FAIL records, which came from splitting the replay.
- Part d: PASS (9146feeb).
- Part f: closures: half 2 of 2 PASS (37d43db7, 23 of 45 scripts, `tests/stress.py` among them); half 1 has no result yet. The merge waits for both halves to pass or for GitHub's closures job to pass at this head. An under-scope found for this head withdraws this verdict.

The head merges cleanly with main at 01d958b47377.

The earlier verdict asked for a green run of `tests/stress.py` before the merge. Part a ran it on the batch and passed.

## Notes

- Note: binding-deviation: P845's binding asks that a planted 10% slowdown reads fail; at this head nothing under 1.414x fails. The question was put to tvofi and had no answer when this was written; the coordinator accepted the deviation under mandate 7995383668 (scope all, in force), and the body records that. Reason: unchanged trees read 1.0508x and 1.0659x in two of three runs, so a limit tight enough to catch 10% also fails unchanged code. Carry: dismissed: accepted under the mandate
- Note: accumulation: with a baseline the absolute 68.54x budget is not enforced, so a series of pushes each under 1.414x is not refused by this check; the per-scenario table and ceiling still bound it. Carry: dismissed: P845's binding chooses the same-host comparison
- Note: one of the earlier reviewer's 12 mutants survives (the call site replaced by True). Carry: dismissed: a test-side guard the body does not claim is pinned
- Note: the earlier verdict's remaining notes stand unchanged. Carry: dismissed: each was dismissed there with its reason
