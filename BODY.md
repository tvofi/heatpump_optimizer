Pre-assembled Tools Batch 3 on top of `origin/main` (`aa618b5ad146`) combining five merge-verdicted governance, tooling, test-comment, self-test, and RCA branches (plus `ci_predict.py --apply-inert` for `tests/closures.json`) that merge cleanly with zero production-code overlap, zero `VERSION`/`manifest.json`/`RELEASE_NOTES.md` edits, and zero budget raises:

1. `76bdc70197dc919e1489dde94bd73622c3a6bcfd` (`r12-gov-selftest-refusals`): pin governance self-test refusals, add `tools/audit/seat/selftest_mutants.py`, and grade `r10_deeplink_mutants.py`.
2. `fe39ece68414a81d92d21b2bced6230bc0b520a2` (`text-comments-tooling-tools`): align tooling comments and docstrings across `tools/`.
3. `7eb934e19387a2cb25c039326af0b62ceb658aa3` (`selftest-time`): run `round_metrics_selftest.py` mutants in the fold worker pool and record its `selftest_scope.py` read.
4. `81e323646da7044b3ddbe31da8c9d7089cf4f69c` (`rca-r12-released-heat-defects`): root-cause analysis of three released heat defects (`dev/audit/rca/R12-released-heat-defects.md` and `held_freeze.py`).
5. `07761b5142015ba0e9e5234181932b0f02e719f3` (`text-comments-tooling-tests`): align comments and docstrings in `tests/` and `dev/audit/harnesses/`.
6. `e9baed6a4a9820c3db0bba2b71298ea6caf20d4f`: record `inert_reads` in `tests/closures.json` for `tools/audit/seat/row_position.py` and `tools/audit/seat/run_twins.py` via `ci_predict.py --apply-inert`.

Omitted from this batch: `58a1c10d0c072911b93a259113092c1e6f05e98d` (`owner-install-replay`) conflicts with PR `#4945` (`c928183fd6f4`) in `tests/entities.py` and waits for `#4945`; `30d0087e96687ff166195f9469247dd4269b5ce1` (`owner-release-speed`) is already an ancestor of PR `#4945` (`f2c3276b30c`); `f3f7484f443d` (`owner-finder-pairs`) triggers an `agreement.mjs` `UNREGISTERED "D(?:[0-9]+|X0)"` failure in `tools/audit/seat/finder_overlap.py` against `tools/audit/seat/ref_privacy.py` (while `governance.yml` restores `tools/policy/agreement.mjs` from `origin/main`); `081f855e0a40e52d05b67678c54659269b6fe262` (`text-dev-docs`) conflicts in `tools/ci/selftest_closures.json` against both `origin/main` and `#4945` and edits `RELEASE_NOTES.md`.

## Head

e9baed6a4a9820c3db0bba2b71298ea6caf20d4f

## Mutation proof

Each constituent branch (`76bdc70197dc919e1489dde94bd73622c3a6bcfd`, `fe39ece68414a81d92d21b2bced6230bc0b520a2`, `7eb934e19387a2cb25c039326af0b62ceb658aa3`, `81e323646da7044b3ddbe31da8c9d7089cf4f69c`, `07761b5142015ba0e9e5234181932b0f02e719f3`) carried its own merge-verdicted failing-first and mutant checks on its source review. Across the assembled batch on `origin/main`:
- `python3 tests/structure.py` (`STRUCTURE RATCHET PASSED`, 25/25 metrics at or under `tests/structure_budgets.json`)
- `node tools/policy/policy_lint.mjs` (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`)
- `node tools/policy/brief_lint.mjs` (`TOTAL: 0 error(s) across 43 file(s)`, fixtures `13` and `10` errors ok)
- `python3 -I tools/audit/seat/ref_privacy.py --check` (`0 refused`)
- `python3 -I tools/audit/seat/tmp_paths.py --check` (`0 refused, 0 stale allow entries at HEAD`)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` (`0` predicted reds after `tests/closures.json` update)
- `git merge-tree --write-tree origin/main HEAD` and `git merge-tree --write-tree c928183fd6f4 HEAD` both exit 0.

## Null control

`origin/main` at `aa618b5ad1461b66b60f3ced11609eff1dbfab0d` lacks the five merged branches and the two `inert_reads` entries (`tools/audit/seat/row_position.py`, `tools/audit/seat/run_twins.py`) and merges cleanly with both `HEAD` and `#4945`.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
