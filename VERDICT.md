Fix review: merge e9baed6a4a9820c3db0bba2b71298ea6caf20d4f

Reviewed `origin/handoff/r12-batch-tools-3` at `e9baed6a4a9820c3db0bba2b71298ea6caf20d4f` (body ref `26dd0b7d31e8d0514714a11d249fb50c9f73d07b`, merge base `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`).

## Assembly Verification
- All 5 merged branches match the expected commits:
  1. `76bdc70197dc919e1489dde94bd73622c3a6bcfd` (`r12-gov-selftest-refusals`)
  2. `fe39ece68414a81d92d21b2bced6230bc0b520a2` (`text-comments-tooling-tools`)
  3. `7eb934e19387a2cb25c039326af0b62ceb658aa3` (`selftest-time`)
  4. `81e323646da7044b3ddbe31da8c9d7089cf4f69c` (`rca-r12-released-heat-defects`)
  5. `07761b5142015ba0e9e5234181932b0f02e719f3` (`text-comments-tooling-tests`)
- Tip commit `e9baed6a4a9820c3db0bba2b71298ea6caf20d4f` modifies only `tests/closures.json`, adding `"tools/audit/seat/row_position.py"` and `"tools/audit/seat/run_twins.py"` under `inert_reads["tests/entities.py"]`.
- `git diff origin/main...HEAD --name-only` touches zero `custom_components/` files, zero `VERSION` / `manifest.json` / `RELEASE_NOTES.md` files, zero `*_budgets.json` files, and zero golden claim files.

## Checks Executed
- `git merge-tree --write-tree origin/main HEAD`: exit 0 (`007c95f4169ce25847435713f13ae937fed6be37`).
- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, 115 counting rules hold).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: exit 0 (`CI PREDICT: no closures, fast, governance or instrument red predicted against aa618b5ad146 (a data-file read is not seen)`).
- `node tools/policy/brief_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 43 file(s)` + all fixture/regression checks pass).
- `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`).
- `python3 tools/audit/seat/ref_privacy.py --check`: exit 0 (`0 refused`).
