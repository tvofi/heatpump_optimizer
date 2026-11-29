R11-SELFTEST-SCOPE-P3, the selftest-absorb bot job (carry 8689c635). This follows the owner's ruling of 2026-11-29, option 1. D1: the self-test scope table `tools/ci/selftest_closures.json` alone is outside code ownership. D2: a pull request whose diff is that table alone, opened by its own job, merges on that job's guard and review. Until now the beatd row `selftest-absorb` absorbed main's red or owed self-test runs and force-pushed `handoff/selftest-absorb`, and a seat still had to open, review and merge the table. This PR moves that last step into CI.

**This diff touches `.github/` and `.github/CODEOWNERS`.** It adds `.github/workflows/selftest-absorb.yml`, edits a comment in `.github/workflows/governance.yml`, and adds an unowned `/tools/ci/selftest_closures.json` line after `/tools/ci/ @tvofi` in `.github/CODEOWNERS`. These are code-owned paths. **The approval is the orchestrator's, under mandate 6893738184**, which covers the code-owned approval as it did for #3708's D1/D2 (`dev/programme/RULINGS.md`, 2026-11-18).

- `.github/workflows/selftest-absorb.yml`: on a CI completion on main or on the standing ref, it runs main's copy of `tools/audit/seat/selftest_absorb.py land`. The job's `GITHUB_TOKEN` is read-only. Writes go through `tools/pr/app_mint.sh`, `hpo-author` to push, open and merge, and `hpo-approver` to approve. The job's exit is the `land` call's exit.
- `tools/audit/seat/selftest_absorb.py`: adds `automerge_refusals` (the guard), `land`, `pr_body` and the hold. The guard admits only the author App, the same-repo standing branch, an open pull request with no conflict, and a diff that modifies the table alone. `land` approves once per head and merges pinned to that head. A pull request another author opened on the standing ref is refused first (`LAND foreign`, rc 1), before any dismissal, push or re-body. A head that `verify` refuses gets its approvals dismissed, then a re-absorb, a push and a re-body. A ruleset refusal while required checks run is PENDING, green, with the head held. Any other refusal is red. The self-test pins the workflow and the CODEOWNERS line. The workflow pin refuses any `github.event` field in the jobs except the event's name, using its own rule rather than `tests/entities.py`'s gate-sweep grammar.
- `.github/CODEOWNERS` (D1): only the table becomes unowned; the rest of `/tools/ci/` stays `@tvofi`.
- `tools/pr/app_mint.sh`: `MINT_ID` names the identity files, defaulting to `hpo-author`.
- `tools/audit/seat/beat_jobs.py`, `beatd.jobs.json`: the `selftest-absorb` row runs `beat` without `--push`, as a monitor, and no longer passes `HPO_IDENTITY_DIR`. The workflow is the one actor that pushes the standing ref.
- `tests/closures.json`: `tests/entities.py`'s closure is re-recorded on Linux and now lists `.github/workflows/selftest-absorb.yml`, 615 files. It took two steps (#1071 route): first `--partial --allow-failures`, because the only FAIL was the classification check this recording repairs, then a plain `--single` at rc 0.
- `tools/ci/selftest_closures.json`: the `selftest-absorb` step is re-recorded (`record --step selftest-absorb`) after prepr's ci-predict named it UNDER-SCOPED.

## Head

`221382addfa6966f31365d059768a0ac7c509db7`: the fix commit `6ad85be9920669a4a7f952dc3212e26704203522` over `b0e56a52d1f97a23222ec51a9dfca20623cb1c85` (the head verdict/3972 blocked), merged with the pull request's live head `f7ded5b000156dd5eeaed99a39351bc949ce96ba` (the merge-main bot's `ci: merge main`, over the closures-autofix commit `e3c6d0d5`), so the handoff drops no commit the pull request carries (merge `f32e07822be30b2f4ef2a2300afc358c16c9c819`), then `221382ad`, which pins `write`'s payload-directory removal (a prepr diff-mutant survivor). Merge base `7a381f1bd1bb75b4d4c12fb477bf39d007fc3b62`; `git merge-tree --write-tree origin/main HEAD` at origin/main `1d9255838fc8e435594697b15e752b9572a6922a` exits 0, so no merge of main (2026-11-29 UTC). The self-test figures below were re-run at this head.

## Block answered (verdict/3972)

1. `approve_any_head` (any APPROVED review by the approver App counted as approval at the head): the new case `land: an approval at an older head is not one at this head: the approver App reviews the live head, then the merge` gives the pull request one APPROVED review at `0*40` and a head of `9*40`. It asserts one POST review whose `commit_id` is the head, then the merge. The in-file mutant `approve_any_head` is the reviewer's exact replacement (`any(True for r in approvals(p, num))`), and this case kills it.
2. Foreign pull request force-pushed: `land` now returns `LAND foreign #N` straight after reading the pull request, when its author id is not the author App's. That is before the guard, the dismissal and `beat --push`. The late check after the push is deleted. The case `land: a pull request on the standing ref by another author is refused before any write: ...` now has an APPROVED review on the foreign pull request, so a dismissal would show. It asserts no curl write at all, `app_push` run 0 times and the CI runs API read 0 times. Alternative not taken: keep the push and pin it as intended. That loses because the push rewrites another author's head on every CI completion and still leaves the job red.
3. The optional note: `land: the standing ref is fetched before verify reads the head (else verify cannot resolve it)` asserts the `+refs/heads/handoff/selftest-absorb` fetch argv is called before verify's first `grows` call. Mutant `standing_unfetched` (the fetch disabled) is killed by it.

## Mutation proof

`python3 -I tools/audit/seat/selftest_absorb.py --self-test` at the head prints `selftest_absorb self-test: 106 checks, 0 failed`. Each mutant below is killed by its aimed check:
- The guard: `guard_any_author`, `guard_any_branch`, `guard_open_any`, `guard_conflict_ok`, `guard_any_files` and `guard_any_status`. Each is killed by `the guard refuses ...` for its arm: another bot's id, a fork's same-named branch, a closed pull request, a conflict with main, a second file, and the table deleted.
- `land`: the mutants are `land_unguarded`, `land_unverified`, `land_no_hold`, `review_every_pass`, `review_as_author`, `review_refusal_ignored`, `merge_unpinned`, `pending_is_red`, `any_refusal_pending`, `no_approver_merges`, `no_dismissal`, `foreign_written`, `approve_any_head`, `standing_unfetched`, `write_tempdir_leaked`, `push_refusal_opens` and `record_owed_opens`. Each is killed by its own `land: ...` check. For example, `merge_unpinned` and `review_as_author` are killed by `land: an open table pull request the guard and verify pass is approved by the approver App at its head and merged by the author App pinned to it`, and `no_dismissal` by `land: a head verify refuses is never approved or merged: the approver App's approvals are dismissed ...`.
- The workflow pin (`workflow_cases`): each of the eight plants reads as a defect (`... each plant reads as a defect`). The plants are a pull request's head checked out, a write grant, no ref guard, a second mint routine, the exit swallowed, the approver unminted, a push event, and a payload field in a step.
- Absorb and verify (carried from the beat row): `failure_not_red`, `window_*`, `absorb_at_run_head`, `remain_ignored`, `verify_*`, `jobs_page_unguarded`, `absorb_rc_ignored` and `clean_absorbs`. All are killed.

`python3 tools/audit/seat/beat_jobs.py --self-test` prints `beat_jobs self-test: 311 checks, 0 failed`, and the row's `--push` is gone. Failing first, this pass: the new test cases run over b0e56a52's production code print `102 checks, 2 failed`. The two failures are the foreign case (the dismissal and push happen) and the retired `foreign_rebodied` mutant, whose site moved. The older-head and fetch cases pass there, because they pin behaviour that was already correct; the mutants `approve_any_head` and `standing_unfetched` are what show those two cases detect. Failing first for the original diff: at the merge base, `land`, `automerge_refusals` and the workflow do not exist, so none of these checks can run there.

## Null control

- `land null (green run 44379511133): nothing open, nothing owed: no push, no write, clean, rc 0`, and `null (green run 44379511133): CLEAN, rc 0; no download, clone, absorb or push`.
- `CODEOWNERS (D1)`: the table alone is unowned and the rest of `/tools/ci/` stays owned. Null: without the exemption line, the table is owned.
- `land: no approver identity`: there is no review and no merge attempt, and the pull request keeps the manual review.
- The `tests/entities.py` null: a plain `PYTHONPATH=tests/hastub python3 tests/entities.py` at 3facc58c printed `1 of 2821 ENTITY CHECKS FAILED`, and that one FAIL was `every tracked file is either measured or deliberately classified [... .github/workflows/selftest-absorb.yml]`. The plain `--single` re-record at d3e821d0 exited 0. The closure diff is that one path, plus the rc field from the two-step merge.

## Figures

- `python3 -I tools/audit/seat/selftest_absorb.py --self-test`: `106 checks, 0 failed` at the head; `102 checks, 2 failed` with the new cases over b0e56a52's production code (the null control).
- `python3 tools/audit/seat/beat_jobs.py --self-test`: `311 checks, 0 failed`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `./tests/derive_closures.sh --single tests/entities.py` (Linux): `tests/entities.py 615 files`, exit 0.
- `python3 tools/ci/selftest_scope.py record --step selftest-absorb` (Linux): `recorded 1 step(s) ... 0 failed [], 0 broken trace(s)`.
- `python3 tests/closure.py select --diff b34a7a2386fc`: `MODE: FULL`, because `tools/ci/selftest_scope.py changes the gate itself`. The full suite is CI's, and prepr's `closures` step leaves the re-record to CI.

## Unpinned sites

The rule: `python3 -I tools/audit/seat/mutant_run.py --diff 7a381f1bd1bb...HEAD --cmd "bash -c 'python3 -I tools/audit/seat/selftest_absorb.py --self-test >/dev/null && python3 -I tools/audit/seat/beat_jobs.py --self-test >/dev/null'" --max-mutants 40 --report-only --in-place`, which covers both self-tests the diff's added `.py` lines answer to. At `f32e0782` it printed three SURVIVED lines. prepr's run, which drives the selftest_absorb self-test alone, printed nine; the six extra were `beat_jobs*` sites that only `beat_jobs.py --self-test` drives, and they are killed under the rule above. Dispositions:
- `tools/audit/seat/selftest_absorb.py:403 CALL_DEL` (`shutil.rmtree` in `write`'s `finally` dropped): killed in `221382ad` by `land: each write's payload directory is removed once the write returns`, in-file mutant `write_tempdir_leaked`.
- `tools/audit/seat/selftest_absorb.py:403 CONST_SWAP` (`ignore_errors=True` to `False`): equivalent on every path the job reaches. `d` is the pass's own fresh `mkdtemp`, holding the two files `write` wrote, so the removal raises only under outside interference. A check would have to fake an `rmtree` failure, which pins the stub, not the job.
- `tools/audit/seat/beat_jobs_selftest.py:696 STMT_DEL`: the site is a check of the self-test itself (`selftest-absorb: the table row runs every 1800 s ...`). Deleting it removes a test, not behaviour, so no run of that self-test can kill it. Under the rule above, the CONST_SWAP mutant on that check's `env_pass` comparison (line 698) is killed, so the check itself reads the row.

## Red checks

- `tests / fast (3.14, 2/4)` at f7ded5b0 (job 141453079908): `1 of 2821 ENTITY CHECKS FAILED`, the check `RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it; dropping the fast skip is refused (U5, null control)`. That check pins `tests/run.sh`, which this diff does not touch; it arrived with main's merge in f7ded5b0. `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head, which carries that merge, prints `ALL 2821 ENTITY CHECKS PASSED`, rc 0, so the red does not reproduce on this tree. No cheaper detector is owed by this diff; CI re-proves it at the handoff head.
- `tests / closures` at b0e56a52 (run 46290219755, step `Fail if tests/closures.json under-approximates`): `UNDER-SCOPED: tests/harness_headers.py really reads 1 file(s) the committed closure does not list: .github/workflows/selftest-absorb.yml`. It was repaired by the closures-autofix commit `e3c6d0d5` (`ci: re-record closures`), which this head carries. Cheaper detector: none in the local toolchain. `ci_predict.py` printed `no closures ... red predicted`, because the read is a directory scan of `.github/workflows/` that no changed file's own self-test makes (its stated blind spot). Only a recording of `tests/harness_headers.py` finds it, which is the CI job itself. Repairing it is the autofix lane's job by `ci-autofix.md`, so no countermeasure is built.
- Predicted, and repaired before the handoff: `tests/entities.py`'s classification check refused the new `.github/workflows/selftest-absorb.yml` as UNCLASSIFIED. It is repaired by the Linux closure recording in 885385d6 and d3e821d0. The cheaper detector is `tools/pr/ci_predict.py` (prepr step 6b), which predicted the red. It was run.
- Predicted, and repaired before the handoff: `governance / instrument-self-tests`, step `selftest-absorb` UNDER-SCOPED (files, probes, dirs and index). It is repaired by `record --step selftest-absorb` in 06db2c33. The cheaper detector is the same `ci_predict` arm, which was run.
- Main's to absorb, not this diff's: `instrument-self-tests` notes on steps `beat-job-rows` (misses `tools/audit/seat/session_yield.py`, `tools/ci/shards.py` and `tools/merge/d6_register.py`) and `orchestrator-tick` (misses `tools/ci/shards.py`). ci_predict marks both `the merge base draws it too, main's to absorb`. They are the selftest-absorb job's own input, and no cheaper detector than that job exists.

## Forward-carry

none

## Friction

none
