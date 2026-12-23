Raises three CI job limits that cut work which was still making progress, each measured below. No check logic, permission, trigger or coverage scope changes.

| job | file | from | to |
|---|---|---|---|
| `tests / graders-head-copy` | `.github/workflows/tests.yml` | 10 | 20 |
| `governance / policy-docs` | `.github/workflows/governance.yml:75` | 10 | 20 |
| `tests / closures` | `.github/workflows/tests.yml` | 100 | 150 |

`_PT_JOB_CANON` in `tests/entities.py` restates `graders-head-copy` and moves with it. Nothing read the `closures` value, so `tests/entities.py` gains one floor check: the limit must be 112 minutes or more.

**The two 10-minute jobs** (measured while diagnosing #4834)
- Run `51167226096` cancelled `tests / graders-head-copy` twice at 10m 15s, inside `field_coverage.mjs` (484 s and 486 s, after an 82 s checkout and 42 s of `policy_lint.mjs`).
- `governance / policy-docs` job `158028547696`, on #4834's run at `ddc487de`, took 9m 47s in all, 370.6 s of it in `field_coverage.mjs`: 13 s inside its limit. `dev/audit/rca/R10-RCA-FAMILY-POLICY-DOCS-TIMEOUT.md` set its follow-up trigger at 5 minutes.

**Why 150 for `closures`** (Actions API, jobs started 2026-12-07 to 2026-12-23)
- 267 distinct concluded jobs. The 122 successes of 20 minutes or more, which leaves out the fast arms, run from 20.1 to 99.0 minutes: median 52.6, p90 83.5, and 11 at 90 or more. The slowest is job `157209464706`.
- Six were cut at 100.3 minutes, all started 2026-12-22 or 23: `157930854596`, `157939151560`, `158032917957`, `158149333572` (this pull request), `158161538437` (#4839) and `158197436907` (#4845). No #4834 `closures` job in this window was cut by the limit.
- The finished runs understate the need, because the slowest never finished. Each cut job's log shows which scripts it had not recorded; at their median time in ten full recordings, scaled by that job's own speed, the six needed 4.7 to 11.0 minutes more, so 105.0 to 111.3 in all. This is a projection: it adds the remaining scripts end to end, as if on one lane.
- `tests/stress.py` alone took 27.8 to 48.6 minutes across those sixteen jobs, so runner speed drives the spread.
- 150 leaves 38.7 minutes over the longest projection and 51.0 over the slowest finish. 120 would leave 8.7, less than the spread of that one script.

**What it costs.** A hung `closures` job holds its runner 50 minutes longer, and where it is the last job to end, so does the verdict of `gate`. A job that finishes costs nothing more.

**No other limit cuts it first.**
- The recording step has no limit of its own; the only step limit in the job is the fast arm's 5 minutes. `tests/derive_closures.sh` sets none.
- `ci-ratchet`, `closures-autofix`, `pr-contract` and `gate` start after it, so their limits do not run while it does. `gate`'s 720 s wait re-reads its own run's listing after that.
- `tests / mutation` (160) and `tests / mutation-pins` (350) already allow a longer run.
- `merge_train.py`'s wait on an unfinished run is bounded by its polls (24, about 97 minutes). It reports TIMEOUT and cancels nothing; a run past 97 minutes already met that bound under the old limit.

Both workflow files are code-owned: `@tvofi`'s review is required before the merge.

## Head

`225d5deb5b2f0d74c145f1f6cd91370536bac1f5`

It adds one commit to the reviewed head `c5a8801ae565233a86f25244cf84690123a0d684`: the `closures` limit, its floor check, and the wording of the `policy-docs` comment.

## Mutation proof

The new check, extracted from `tests/entities.py` and run against the head's `tests.yml` with only the `closures` limit changed:

- 150 (head): ok
- 100: `FAIL the closures job's limit clears its longest projected re-record -- timeout-minutes='100', want 112 or more`
- 111: FAIL. 112: ok.
- limit absent, or present only at step indentation: FAIL, `timeout-minutes=None`

`graders-head-copy`, re-run by the reviewer at `c5a8801a` (`ev/mutants.txt` on `probe/rev-4840-3c2939e9`): `tests.yml` back to 10 fails 2 of 3 checks (`10 != 20`), `_PT_JOB_CANON` back to 10 fails 2 of 3 (`20 != 10`), and the head passes 3 of 3. This commit touches neither.

No check reads the `policy-docs` value: setting it back to 10 leaves all three passing.

Local runs at the head: `tests/structure.py`, `tests/closure.py no-copies` and `tools/ci/gate.py --self-test` pass. `tests/entities.py` ran to its end once: 3254 of 3255 checks passed, the new one among them, and one failed: "a stand-in on PATH wins in a bash -c under a BASH_ENV that re-prepends a toolchain (#2835)". It reads neither workflow file, and it did not fail again: it passes alone and with the suite run in order up to it, both at the merge base `7aaeca63f4` and at this head. `prepr.sh` was running beside the failed run; the cause is not established. `prepr.sh` ran scoped, its code and closure steps skipped.

## Null control

At the reviewed head `c5a8801a` the `closures` limit reads 100, the value the new check refuses. At `c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00` on main, `graders-head-copy` and `policy-docs` both read 10.

## Figures

none

## Red checks

At `c5a8801ae565233a86f25244cf84690123a0d684`:

- `tests / closures` (check-run 158149333572): cancelled by its own limit, "The job has exceeded the maximum execution time of 1h40m0s", with 30 recordings finished and the rest unstarted or just begun. Cause: the full re-record grew to the limit while the limit stayed at 100, state (d), a sound process whose precondition changed. This head raises the limit. Cheaper detector: none for one slow runner, since a duration is only known by running the job. The floor check, a few milliseconds in `tests/entities.py`, refuses a return to a limit already known to be short; it does not notice further growth.
- `gate` (check-run 158221560173): `FAIL tests / closures: cancelled (this run)`. It has no cause of its own and no cheaper detector.

R12-OWNER-CI-GRADERS-TIMEOUT owns the `closures` limit, and this head repairs it.

## Forward-carry

- `tools/policy/field_coverage.mjs` runs past the 5-minute follow-up trigger (370.6 s on job `158028547696`). Owner: R12-GOV-merge-integrity, the only group at `plan/r12` that lists the file. R12-GOV-metrics' brief does not cover it, and neither brief mentions the running time, so the orchestrator adds this item to the owner's. Carry: dismissed: the owner R12-GOV-merge-integrity is a round-12 group, on no roster this audit reads, so its marker cannot resolve here

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
