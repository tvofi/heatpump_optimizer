Fix review: blocked 7a073f7ecac8cd1dec6686ff4eba42e3db08febf mutation-vacuous: land_open_refusal_ok, mint_id_ignored, dismiss_as_approver, wf_cancel_in_progress

bus-nonce: 00660cb3148389a1b6788058fa60ccf1

Round 1 (first review, scope full).

## Block

Targeted mutants on lines this PR adds survive every self-test whose step reads them (driver `ev/mutant-driver.py`, output `ev/targeted-mutants.txt`; the tree was restored after each run):

- `land_open_refusal_ok` (`tools/audit/seat/selftest_absorb.py` `land`): `if not 200 <= code < 300: return 1, ... open-refused` changed to `if False:`. `selftest_absorb.py --self-test` reads 106 checks, 0 failed. A POST or PATCH the API refuses then prints `LAND opened #None` / `updated` at rc 0. The job goes green while no table pull request opens, which contradicts the docstring's "1 a refused write". This is the most serious of the four.
- `mint_id_ignored` (`tools/pr/app_mint.sh` `mint_identity`): `id="${MINT_ID:-hpo-author}"` changed to `id="hpo-author"`. It survives `selftest_absorb.py` (106/0), `app_push.sh --self-test` (235/0) and `body_patch.sh --self-test` (109/0). The workflow pin only checks that the string `MINT_ID=hpo-approver mint_identity` appears. Nothing checks that app_mint.sh honours it. Under this mutant the approving review is posted with the author App's token.
- `dismiss_as_approver`: in `land`, the dismissal is written with `approver` instead of `author`. This changes behaviour when there is no approver identity, because `approver` is None. No check pins which App dismisses.
- `wf_cancel_in_progress` (`.github/workflows/selftest-absorb.yml`): `cancel-in-progress: false` changed to `true`. The header says "none cancelled", but `workflow_defects` does not read the concurrency block. This one is close to equivalent, because the next pass re-reads live state.

Killed by my targeted mutants: `guard_no_head_repo`, `review_no_commit_pin`, `verify_grows_rc_ignored`, `verify_regen_rc_any`, `land_reopens_on_update`, `codeowners_line_removed`, `wf_secret_extra`, `wf_branch_any`, and `beat_row_pushes` (beat_jobs 2 failed). Two of my planned mutants did not run because their anchor is not unique: `guard_login_only` and `guard_base_any`. The PR's own `guard_any_author` and `guard_any_branch` cover those arms. Repair: one `land_cases` case where the open or PATCH write returns non-2xx and the result is rc 1 `open-refused`, one app_mint.sh case where `MINT_ID=hpo-approver` reads `hpo-approver.{appid.txt,pem}`, a pin on the dismissing header, and `cancel-in-progress: false` added to `workflow_defects`.

## Findings

- Note: figure: the body's `selftest_absorb.py --self-test` figure "100 checks, 0 failed" reads 106 checks, 0 failed at this head. Commits 6ad85be9 and 221382ad added checks after the body's figure was taken. Carry: dismissed: paperwork the fixer updates in the re-cut body
- Note: hardening: `verify` regenerates over whatever `--run` ids the head's commit message names. Neither it nor `beat(runs_given)` checks that a run is a ci.yml push run on main. A writer of `handoff/selftest-absorb` could name another run's `selftest-closures` artifact. The impact is bounded by `grows`: the table only gains reads, which widens self-test scope. Every such writer already holds repository write access. Carry: dismissed: bounded to table growth, which only widens scope, and by the standing ref's writers being the repository's writers

## Evidence

- Head reviewed: 7a073f7ecac8cd1dec6686ff4eba42e3db08febf (`ev/HEAD.txt`). The body's `## Head` names it.
- `git merge-tree --write-tree origin/main 7a073f7ecac8cd1dec6686ff4eba42e3db08febf`: rc 0, so it merges cleanly.
- Role contracts: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so they are current.
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched. Both claim files are byte-identical to the merge base, and no golden fixture is touched.
- Re-runs at the head (`ev/reruns.txt`): `selftest_absorb.py --self-test` 106/0, `beat_jobs.py --self-test` 311/0, `tests/structure.py` STRUCTURE RATCHET PASSED. The PR's named MUTANTS table runs inside the self-test and is all killed.
- Finder's harness: none is named. The PR implements the owner ruling of 2026-11-29 (option 1). There is no audit finding to measure at both ends.
- CI: `merge_train.py classify` read `WAIT ... pending: gate red: none` across 7 polls from 22:03 to 22:10 UTC (`ev/classify.log`). I stopped waiting because this verdict is a block on tests, which CI does not decide. `tests / nightly-status` read failure in the packet digest. It is not in the `owed-reds` set, so it is unowed.
- Not re-derived: the `tests/entities.py 615 files` closure figure and the `record --step selftest-absorb` re-record. These are CI's heavy runs, cited and not re-run.
- Code-owned paths: `.github/` and `.github/CODEOWNERS`. The body claims approval under mandate 6893738184. That approval is for the owner or orchestrator at merge, and this review does not judge it.
