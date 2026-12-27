Fix review: merge d5e39d1a1fe43fa74b5f672cf5776be3f2eab990

Fast local delta review of PR #4945 (`fix/r12-batch-tools-2`, r3) at `d5e39d1a1fe43fa74b5f672cf5776be3f2eab990` over prior reviewed head `c928183fd6f4dd10d4ea20c2aa93834aa4acda33` (`origin/probe/pre-4945-c928183f-local`, `Fix review: merge`).

## Delta Scope (`c928183fd6f4..d5e39d1a1fe4`)

- Single commit `d5e39d1a1f` (`ci(r12): use throwaway_git_clone in loop_ledger and move look-back span to features_actuation`).
- Exactly 3 files changed:
  - `tools/audit/seat/loop_ledger.py`: imports `throwaway_git_clone` and replaces raw `git clone` at line 1488 with `throwaway_git_clone(f"file://{repo}", shallow, "-q", "--depth", "2")`.
  - `tests/features_model.py` (-243 lines) -> `tests/features_actuation.py` (+243 lines): exact 243-line look-back span moved verbatim (only a single leading/trailing blank line differs).
- `custom_components/` untouched in delta.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `*_budgets.json` untouched vs `c928183fd6f4` (vs merge-base, `tests/structure_budgets.json` has only a 1-line reduction `module_excess_loc: 19720 -> 19719`, zero raises).
- `git merge-tree --write-tree origin/main d5e39d1a1fe43fa74b5f672cf5776be3f2eab990`: `523bf568da86fa41d208bb61ced1132bd645ee48` (clean merge, exit 0).

## Verification on Linux Worker (`x86_64`, Python 3.14)

- `python3 tests/throwaway_git.py --check`: exit 0 (`0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`).
- `python3 tools/audit/seat/loop_ledger.py --self-test`: exit 0 (`loop_ledger self-test: 0 failed`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: exit 0 (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: exit 0 (`ALL 716 FEATURE CHECKS (MODEL SEAM) PASSED`).
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: exit 0 (`ALL 638 FEATURE CHECKS (ACTUATION SEAM) PASSED`).
- `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`).
- `python3 tests/env_drift.py --all`: exit 0 (`NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`; `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (`0 refused`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused, 0 stale allow entries at HEAD`).

## Ancestry Check Note

- Verified `origin/probe/pre-simplify-p05-bee65f63-local` (`954075d98eca1b3479843a6b4b0d33d727cbaec4`): `ev/HEAD.txt` = `bee65f63dc89236c981610813abc9e9b350405c3`, `verdict.md` opens with `Fix review: merge bee65f63dc89236c981610813abc9e9b350405c3` (`pending-ci: gate`, all notes `Carry: dismissed: ...`).
