Fix review: merge 13639a74debc342fb97a09054d04bde88fad80f6
pending-ci: gate

Round 2 of R12-GOV-metrics, a delta review: `git diff 4874e2b04e 13639a74de`, five commits, nine files. Merge base `771c3df737`.

## The first round's findings

1. **Resolved: the #4508 retry classification is tested.** `ghGet` now takes the program it runs, so the fixture hands over raw `curl` output and `curlGet`'s own rule sorts it. The three surviving edits of round 1 were run again on `node tools/policy/policy_lint.mjs`, whose unedited run is rc 0 with 311 pins:

   | edit | `4874e2b04e` (round 1) | here |
   |---|---|---|
   | a curl failure is not transient | rc 0 | rc 1 |
   | `/^5\d\d$/` to `/^[45]\d\d$/` | rc 0 | rc 1 |
   | `/^5\d\d$/` to `code === '502'` | rc 0 | rc 1 |

   Carry: dismissed: resolved at this head
2. Note 2 of round 1 (a 404 on `/pulls/N` voids the window) stands as it was; the delta does not change it.
   Carry: dismissed: the approved design keeps unread fail-closed
3. Note 3 of round 1 (one `bus.sh` self-test row under load) stands; `bus.sh` is not in the delta, and its self-test was not run again.
   Carry: dismissed: seen once under load, not in the delta

## What the delta changes outside tests

Two things, both in `policy_lint.mjs`. The other files change in self-tests, a stub or test code only.

- `ghGet` passes its runner down to `curlGet`. Behaviour is the same: `--stats` over a one-merge window with a stub `curl` made the same requests, counted the same retries and gave the same read-or-UNCHECKED answer at both heads for a first answer of 200, curl exit 28, 404, 403, 503 and 504. Requests were 4, 5, 1, 1, 5, 5 and retries 0, 1, 0, 0, 1, 1.
- `cmdRecordDispositions` drops the `!judged ? [] :` guard on `all`. `all` is used only where `judged` holds, so nothing that prints or exits moves. The dead-window arm of `tests/entities.py` drives it.

No instrument's reading changes, so the finders' harnesses were not run again: round 1's base and head table stands.

## Own mutants

52 single edits, chosen by this reviewer, each beside an unedited control that is green: 48 red, 4 survivors. The survivors:

4. Note: `policy_lint.mjs`, `rcByPr` computed over a window that could not be read (`judged ?` removed) leaves every check run here green. Over `--record --since origin/main~25` with a failed enumeration it prints two more `self-disposing (record-class)` lines, both correct, under `RECORD: n/a`. No count, stored entry or exit code moves. The line was in the head round 1 reviewed and is not in this delta. The body's "64 of 64" does not cover this edit.
   Carry: dismissed: no reading moves, a listing line only
5. Note: `policy_lint.mjs`, `measuredRecord: !!since` to `true` leaves the lifted `tests/entities.py` block green: the fixture's known-bad file holds no record entry to lose. The line is the same at the merge base.
   Carry: dismissed: line predates this change and is unchanged
6. Note: two are equivalent. The 5xx pattern without its anchors: curl always writes three digits. `flow_metrics.pr_patch` without its empty-base test: `git diff "" <head>` fails and leaves the same empty input.
   Carry: dismissed: equivalent edits, nothing to test

The red ones: 12 on the retry and the null pull request, 8 on the failed enumeration, the reseed and the class-word call, 7 on `dora_keys.py`, 4 on `d11lib.py`, 5 on `governance_cost.py`, 3 on `flow_metrics.py`, 2 on `merge_train.py`, 5 on the early-red replay, 2 on `r12_d14_gh_inputs.py`. The `entities.py` ones were judged by the failed-enumeration block lifted out of the file.

## Checks

- `tests/entities.py`: all 3364 checks passed, `tests/structure.py` and `tests/harness_headers.py` rc 0, on this head merged with main `638ef80fdb`. The merge is clean; both ledger files were resolved by their driver. `tests/structure.py` is rc 0 on the head alone too.
- At the head: `policy_lint.mjs` 0 errors and 311 pins; `friction_issues.mjs --self-test` 128 passed; `check-wave-script.mjs` 315 passed; `policy_lint_envmatrix.mjs` 16 outcomes held, 0 did not, its `policy_lint_mutants.mjs` rows included; the self-tests of `dora_keys.py`, `d11lib.py`, `governance_cost.py`, `flow_metrics.py`, `merge_train.py`, `r12_early_red_replay.py` and `r12_d14_gh_inputs.py` rc 0.
- The body's head is the handoff's tip. Its 505 answers and its 2, 100 and 100 wrong ones follow from the fixture's rows.
- Not re-derived here: the body's sweep table, but for the edits above. Shell files are not in the delta.
- No budget file, version, notes, claim file, integration file or policy text is in the delta. The red history was not read here.

The code-owned files the body lists still need tvofi's review.
