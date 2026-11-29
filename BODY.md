R11-SELFTEST-SCOPE-P3, the selftest-absorb bot job (carry 8689c635). This follows the owner's ruling of 2026-11-29, option 1. D1: the self-test scope table `tools/ci/selftest_closures.json` alone is outside code ownership. D2: a pull request whose diff is that table alone, opened by its own job, merges on that job's guard and review. Until now the beatd row `selftest-absorb` absorbed main's red or owed self-test runs and force-pushed `handoff/selftest-absorb`, and a seat still had to open, review and merge the table. This PR moves that last step into CI.

**This diff touches `.github/` and `.github/CODEOWNERS`.** It adds `.github/workflows/selftest-absorb.yml`, edits a comment in `.github/workflows/governance.yml`, and adds an unowned `/tools/ci/selftest_closures.json` line after `/tools/ci/ @tvofi` in `.github/CODEOWNERS`. These are code-owned paths. **The approval is the orchestrator's, under mandate 6893738184**, which covers the code-owned approval as it did for #3708's D1/D2 (`dev/programme/RULINGS.md`, 2026-11-18).

- `.github/workflows/selftest-absorb.yml`: on a CI completion on main or on the standing ref, it runs main's copy of `tools/audit/seat/selftest_absorb.py land`. The job's `GITHUB_TOKEN` is read-only. Writes go through `tools/pr/app_mint.sh`, `hpo-author` to push, open and merge, and `hpo-approver` to approve. The job's exit is the `land` call's exit.
- `tools/audit/seat/selftest_absorb.py`: adds `automerge_refusals` (the guard), `land`, `pr_body` and the hold. The guard admits only the author App, the same-repo standing branch, an open pull request with no conflict, and a diff that modifies the table alone. `land` approves once per head and merges pinned to that head. A head that `verify` refuses gets its approvals dismissed, then a re-absorb, a push and a re-body. A ruleset refusal while required checks run is PENDING, green, with the head held. Any other refusal is red. The self-test pins the workflow and the CODEOWNERS line. The workflow pin refuses any `github.event` field in the jobs except the event's name, using its own rule rather than `tests/entities.py`'s gate-sweep grammar.
- `.github/CODEOWNERS` (D1): only the table becomes unowned; the rest of `/tools/ci/` stays `@tvofi`.
- `tools/pr/app_mint.sh`: `MINT_ID` names the identity files, defaulting to `hpo-author`.
- `tools/audit/seat/beat_jobs.py`, `beatd.jobs.json`: the `selftest-absorb` row runs `beat` without `--push`, as a monitor, and no longer passes `HPO_IDENTITY_DIR`. The workflow is the one actor that pushes the standing ref.
- `tests/closures.json`: `tests/entities.py`'s closure is re-recorded on Linux and now lists `.github/workflows/selftest-absorb.yml`, 615 files. It took two steps (#1071 route): first `--partial --allow-failures`, because the only FAIL was the classification check this recording repairs, then a plain `--single` at rc 0.
- `tools/ci/selftest_closures.json`: the `selftest-absorb` step is re-recorded (`record --step selftest-absorb`) after prepr's ci-predict named it UNDER-SCOPED.

## Head

`06db2c335602028a5244d19f6664ec776d41af04`. That is four commits over `3facc58c1cfb94221a9144171831ff25b4021235`: two closure commits, one self-test-table commit, and the two code commits beneath them. The merge base is `b34a7a2386fce8a0d095fdcbfb2768c8f36d2356`, which is origin/main's tip, so no merge was needed.

## Mutation proof

`python3 tools/audit/seat/selftest_absorb.py --self-test` prints `selftest_absorb self-test: 100 checks, 0 failed`. Each mutant below is killed by its aimed check:
- The guard: `guard_any_author`, `guard_any_branch`, `guard_open_any`, `guard_conflict_ok`, `guard_any_files` and `guard_any_status`. Each is killed by `the guard refuses ...` for its arm: another bot's id, a fork's same-named branch, a closed pull request, a conflict with main, a second file, and the table deleted.
- `land`: the mutants are `land_unguarded`, `land_unverified`, `land_no_hold`, `review_every_pass`, `review_as_author`, `review_refusal_ignored`, `merge_unpinned`, `pending_is_red`, `any_refusal_pending`, `no_approver_merges`, `no_dismissal`, `foreign_rebodied`, `push_refusal_opens` and `record_owed_opens`. Each is killed by its own `land: ...` check. For example, `merge_unpinned` and `review_as_author` are killed by `land: an open table pull request the guard and verify pass is approved by the approver App at its head and merged by the author App pinned to it`, and `no_dismissal` by `land: a head verify refuses is never approved or merged: the approver App's approvals are dismissed ...`.
- The workflow pin (`workflow_cases`): each of the eight plants reads as a defect (`... each plant reads as a defect`). The plants are a pull request's head checked out, a write grant, no ref guard, a second mint routine, the exit swallowed, the approver unminted, a push event, and a payload field in a step.
- Absorb and verify (carried from the beat row): `failure_not_red`, `window_*`, `absorb_at_run_head`, `remain_ignored`, `verify_*`, `jobs_page_unguarded`, `absorb_rc_ignored` and `clean_absorbs`. All are killed.

`python3 tools/audit/seat/beat_jobs.py --self-test` prints `beat_jobs self-test: 311 checks, 0 failed`, and the row's `--push` is gone. Failing first: at the merge base, `land`, `automerge_refusals` and the workflow do not exist, so none of these checks can run there.

## Null control

- `land null (green run 44379511133): nothing open, nothing owed: no push, no write, clean, rc 0`, and `null (green run 44379511133): CLEAN, rc 0; no download, clone, absorb or push`.
- `CODEOWNERS (D1)`: the table alone is unowned and the rest of `/tools/ci/` stays owned. Null: without the exemption line, the table is owned.
- `land: no approver identity`: there is no review and no merge attempt, and the pull request keeps the manual review.
- The `tests/entities.py` null: a plain `PYTHONPATH=tests/hastub python3 tests/entities.py` at 3facc58c printed `1 of 2821 ENTITY CHECKS FAILED`, and that one FAIL was `every tracked file is either measured or deliberately classified [... .github/workflows/selftest-absorb.yml]`. The plain `--single` re-record at d3e821d0 exited 0. The closure diff is that one path, plus the rc field from the two-step merge.

## Figures

- `python3 tools/audit/seat/selftest_absorb.py --self-test`: `100 checks, 0 failed`.
- `python3 tools/audit/seat/beat_jobs.py --self-test`: `311 checks, 0 failed`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `./tests/derive_closures.sh --single tests/entities.py` (Linux): `tests/entities.py 615 files`, exit 0.
- `python3 tools/ci/selftest_scope.py record --step selftest-absorb` (Linux): `recorded 1 step(s) ... 0 failed [], 0 broken trace(s)`.
- `python3 tests/closure.py select --diff b34a7a2386fc`: `MODE: FULL`, because `tools/ci/selftest_scope.py changes the gate itself`. The full suite is CI's, and prepr's `closures` step leaves the re-record to CI.

## Red checks

- Predicted, and repaired before the handoff: `tests/entities.py`'s classification check refused the new `.github/workflows/selftest-absorb.yml` as UNCLASSIFIED. It is repaired by the Linux closure recording in 885385d6 and d3e821d0. The cheaper detector is `tools/pr/ci_predict.py` (prepr step 6b), which predicted the red. It was run.
- Predicted, and repaired before the handoff: `governance / instrument-self-tests`, step `selftest-absorb` UNDER-SCOPED (files, probes, dirs and index). It is repaired by `record --step selftest-absorb` in 06db2c33. The cheaper detector is the same `ci_predict` arm, which was run.
- Main's to absorb, not this diff's: `instrument-self-tests` notes on steps `beat-job-rows` (misses `tools/audit/seat/session_yield.py`, `tools/ci/shards.py` and `tools/merge/d6_register.py`) and `orchestrator-tick` (misses `tools/ci/shards.py`). ci_predict marks both `the merge base draws it too, main's to absorb`. They are the selftest-absorb job's own input, and no cheaper detector than that job exists.

## Forward-carry

none

## Friction

none
