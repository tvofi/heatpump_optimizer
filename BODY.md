`tests / ci-ratchet` was red on main at 924ae2c5 (job 147614999783) and 2d1d24a48c (job 147714004842), both on one cause: the window holds CI push run 47899994413, concluded `startup_failure`, whose jobs read answers `{"total_count":0,"jobs":[]}`. `gather_runs` read it with `--paginate --jq '.jobs[]'`, which prints nothing for no jobs, the same bytes as a failed read, so it refused `failed (rc 0) : gh printed nothing`. The 502/500/empty/expired lines earlier in both logs are `--self-test` arms' planted answers, not live reads. Neither case of the brief: not transient (the same run refused two hours apart, and refuses from this container) and no regression in production code; a read rule that cannot tell no jobs from no answer.

Two changes in `tests/ci_ratchet.py`, both needed:
- `_jobs_pages` reads the pages `--paginate` prints back to back; an empty, whitespace-only, truncated or jobs-less page still refuses, as does any gh error (the read rule's retries unchanged).
- `_walk` leaves a `startup_failure` run with no jobs out of the window (no job ran, no tests work, as a prelude-cancelled run); a run of any other conclusion with no jobs still refuses `fail closed`. Without it the read fix only moves the red: the walk refuses the same run and the unread rule escalates it (Figures).

Alternatives: retrying an rc 0 empty body (case (a)) loses, the answer is deterministic and retries would refuse after four reads; filtering `startup_failure` runs out of the listing before the jobs read loses, it leaves `--jq`'s blindness for any other zero-job run and spends the empty-answer distinction.

## Head

442433e46f8828b1ffd39a5ac811be403a18310d, measured on origin/main 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe, 2026-12-09T00:39Z.

## Mutation proof

`mutant_run.py --list --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe...HEAD` draws no mutant (the diff is under `tests/`), so both are by hand, each the fix's own revert, killing check `python3 -I tests/ci_ratchet.py --self-test`:
- M1 `_walk`'s `if not jobs and r.get("conclusion") == "startup_failure":` -> `if False:`: `FAIL a startup_failure CI run with no jobs is out of the window (it did no tests work) -- ci-ratchet: CI push run 7 has no completed `tests / *` job (fail closed)`, `89 checks, 1 failed`.
- M2 the jobs read reverted to main's `--paginate --jq .jobs[]` line (the self-test's fake applies gh's `.jobs[]` when `--jq` is passed): `FAIL a run whose jobs read answers an empty jobs list gathers with no jobs (not a failed read) -- ci-ratchet: gh api repos/o/r/actions/runs/1/jobs?per_page=100 failed (rc 0) : gh printed nothing`, main's CI message verbatim.

## Null control

Self-test arms at the head, all `ok`: an empty body, a whitespace-only body, a truncated page, a page with no jobs list and a 404 on a jobs read each still refuse by name; a `failure`, `success` and null-conclusion CI run with no jobs each still refuse `fail closed`. Main's 78 arms pass unchanged at the head (`89 checks, 0 failed`: 78 + 11 added).

## Figures

- `python3 -I tests/ci_ratchet.py --self-test` at 442433e46f8828b1ffd39a5ac811be403a18310d: `ci-ratchet self-test: 89 checks, 0 failed`.
- `GITHUB_REPOSITORY=tvofi/heatpump_optimizer python3 -I tests/ci_ratchet.py --gather-runs runs.json`, live window: main's copy prints `ci-ratchet: gh api repos/tvofi/heatpump_optimizer/actions/runs/47899994413/jobs?per_page=100 failed (rc 0) : gh printed nothing`; the head prints `push runs: 16 (16 CI)`, two of them `startup_failure` with 0 jobs (47899994413, 47899772944), `_walk` None on each.
- `critical_path_minutes(runs.json, unread=u)` over that window: head `42.162`, `u == []`; main's `_walk` over the same (head-gathered) window refuses `unread 11 consecutive times, escalated (fail closed): CI push run 47899994413 has no completed `tests / *` job`.
- `gh api repos/tvofi/heatpump_optimizer/actions/runs/47899994413/jobs?per_page=100`: rc 0, 27 bytes, `{"total_count":0,"jobs":[]}`; the run reads `CI push completed startup_failure`.
- `python3 tests/closure.py select --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`: `MODE: SCOPED -- 2 script(s) run, 38 scoped out` (tests/doc_claims.py, tests/entities.py); `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 461 checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
