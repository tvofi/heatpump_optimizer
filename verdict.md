Fix review: merge c928183fd6f4dd10d4ea20c2aa93834aa4acda33

Light local adversarial delta review of PR #4945 (`fix/r12-batch-tools-2` at `c928183fd6f4dd10d4ea20c2aa93834aa4acda33`, body `49b200986817441949a477eb68b2500ba0c23973:BODY.md`) over prior head `052c4f73a836b657f3b6cef63bf3d1ad8aa8d210` against `origin/main` (`aa618b5ad1461b66b60f3ced11609eff1dbfab0d`).

## Scope & Commits Reviewed

- `b017fe252afba5d3d2e54187380d6637817902c7`: merge of `origin/main` `60032bc8ebd` (`#4944`) into `052c4f73a836`. Verified zero entries from `origin/main` (`aa618b5ad146`) dropped in `tests/closures.json` or `tools/ci/selftest_closures.json`. The 3 entries present in `052c4f73a836` `tests/closures.json` and absent at `HEAD` (`.claude/workflows/web-decomp-stage.js` in `closures.tests/class_ratchet.py` and `closures.tests/entities.py`; `tools/audit/seat/codeql-triage-poll.sh` in `inert_reads.tests/class_ratchet.py`) correspond to files deleted on `origin/main` (confirmed absent in tree).
- `d6d791e3506269304186115e95e5463ae2e23e11`: `test: import LEAD_BUCKETS from const in features_model` — single-line import change at `tests/features_model.py:12176` (`heatpump_optimizer.accuracy` -> `heatpump_optimizer.const`). Confirmed zero remaining `accuracy` imports of `LEAD_BUCKETS` across `custom_components/`, `tests/`, and `tools/` (`tests/finite_boundary.py:1989` aliases `const as _acc`). `python3 -m py_compile tests/features_model.py` exited 0.
- `3cd64ccc53ff5ae57ee7b7b119746b351fc1e9a5`: merge of `origin/main` `aa618b5ad146` (`#4946`). Exact diff vs parent 1 (`d6d791e3506`) adds one line (`dev/audit/harnesses/r12_outside_why_now.py`) to `tools/ci/selftest_closures.json`. `tools/replay/release_speed.py` is retained in `tests/closures.json` (`closures.tests/class_ratchet.py`, `closures.tests/entities.py`) and `tools/ci/selftest_closures.json` (`release-speed`).
- `c928183fd6f4dd10d4ea20c2aa93834aa4acda33`: `audit(n_silent_zero): filter on repo-relative path, not full path` — replaces `str(path)` with `_rel(path)` at `tools/audit/classes/n_silent_zero.py` lines 109 (`"custom_components"`), 159 (`"tools"`), and 163 (`"tools"`). `_rel(path)` returns `str(path.relative_to(REPO))`; `REPO` is set to repo root in normal mode and to the temp fixture root in `--null`/`--plant`/`--broken` mode. No external module imports `scan()`.

## Fast-Local Verification

- `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_silent_zero.py`: exit 0, `RESULT seams=52 A=1 B=1 C1=2 C2=22 D2=25 D3=1`.
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_silent_zero.py --controls`: exit 0, `RESULT controls_classes=1 failed=0` (null=0, plants A/B/C1/C2/D1/D2=1, broken rc=1).
- Planted mutant in isolated temp dir named `wt-tools-check` (symlinking `custom_components` and `tools/replay`, reverting `_rel(path)` -> `str(path)` at lines 109, 159, 163): patched `rc=0` (`RESULT seams=52 A=1 B=1 C1=2 C2=22 D2=25 D3=1`); mutant `rc=1` (`StopIteration` at `n_silent_zero.py:167`).
- Targeted synthetic check for lines 109 and 159: under a parent directory containing `custom_components`, family `B` false positives on `tools/replay/x.py` = `0` patched vs `1` mutant; under a parent directory containing `tools`, family `D2` false positives on `custom_components/heatpump_optimizer/y.py` = `0` patched vs `1` mutant.
- `git merge-tree --write-tree origin/main HEAD`: `889f141d5474b1ba3092a58627aa9735c835bca8` (clean merge, exit 0).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (zero raises; `module_excess_loc 19719 <= 19719`, `coordinator_attrs 123 <= 123`, `seam_cut_total 400 <= 400`).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (`38 file(s) with a push site, 14 guarded, 3137 line(s) added since aa618b5ad146 judged, 0 refused`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused, 0 stale allow entries at HEAD`).
- `node tools/policy/policy_lint.mjs --pr-body` on `49b200986817441949a477eb68b2500ba0c23973:BODY.md`: `PR-BODY: 0 error(s)` (`rc=0`; `red-history` skipped without `--head`). `BODY.md` addresses all 4 ancestry reds (`tests / closures`, `tests / fast (3.14, 4/4)` — line `11967` confirmed exact at `052c4f73a836`, `tests / replay`, and `tests / nightly-status`).

## Non-Blocking Notes

- `BODY.md` (`## Mutation proof`) has a prose typo: `(with str(path) reverted to str(path) ...)` instead of `(_rel(path) reverted to str(path) ...)`.
- Historical round-11 sweep script `dev/audit/rounds/round11/sweep/N-table-value/D14/table_value/oracle.py:233` still references `mod("accuracy").LEAD_BUCKETS`; it is outside CI execution (listed only under `inert_reads` in `tests/closures.json` for `tests/class_ratchet.py` and `tests/harness_headers.py`).
- Full `tests/entities.py`, `tests/run.sh`, `tests/stress.py`, runtime `tests/features_model.py`, and full `prepr.sh` were not re-run in this light local delta review (owned by GitHub CI and existing `PRE-PR rc=0` receipt `1b348e934855-full` on `origin`).
