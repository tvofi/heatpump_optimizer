Assemble all four merge-verdicted R12 Mutation Survivor Triage batches (B1 + B2 + B3 + B4) into one zero-production batch branch, merged cleanly with `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`, including `#4947`):

- **B1** (`refs/heads/handoff/r12-survivors-b1-dhw-away`, `fa4a1127646681110adf246a4ab6c80130098139`, verdict `54b445424b99`): 54 survivors (`dhw_planner.py`: 30, `away.py`: 24; 35 `killed_by`, 19 `equivalent`).
- **B2** (`refs/heads/handoff/r12-survivors-b2-ext-therm-freq`, `04d74dd1c19d9446f518035935db04bb28dc2f48`, verdict `357f5fc2d8ac`): 62 survivors (`external_heat.py`: 21, `thermal_model.py`: 21, `freq_control.py`: 20; 48 `killed_by`, 14 `equivalent`).
- **B3** (`refs/heads/handoff/r12-survivors-b3-meteo-acc-tariff-in`, `d537e8007593dd859190944229cfba15c05a5b47`, verdict `8e3ccf61a700`): 56 survivors (`open_meteo.py`: 19, `accuracy.py`: 13, `tariff.py`: 14, `inputs.py`: 10; 32 `killed_by`, 24 `equivalent`).
- **B4** (`refs/heads/handoff/r12-survivors-b4-tail`, `84a7e7baab71038ed777419482386ca4b4dc99d4`, verdict `adc4d7edbfd9`): 38 live survivors across tail modules (25 `killed_by`, 13 `equivalent`).

Merge resolution:
- Merged `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) with `--no-ff` into `74bb3f4484a45d389aae579eea9073716f005eff`.
- Only conflict: `tests/features_plan.py`, resolved by keeping `origin/main` (`#4947`) additions followed by PR `#4958` survivor checks (keeping the 3-module B4 span ahead of the single-module B3 tariff span).
- Zero ledger path overlap between `5058e9d108...74bb3f4484` and `5058e9d108..9b4f4fb45d4`; `tests/mutation_ledger/` adds exactly 210 files against `origin/main`.

Combined totals:
- **210 survivors triaged**: 140 `killed_by` + 70 `survivor_triage` (`equivalent`), matching the 210 added `tests/mutation_ledger/**` files 1-to-1.
- **`tests/mutation_survivors.json`**: 218 -> 8 remaining open entries (6 added by `5611498b4ebc` after B1 branched or outside B1-B4 scope, plus 2 skipped nightly rows `repairs.py:ece1b506` and `sysid.py:1152705b`; 0 remaining from any B1-B4 triaged set).
- **Zero production files modified**: `git diff --name-only origin/main...HEAD -- custom_components/ VERSION manifest.json RELEASE_NOTES.md '*_budgets.json' tests/features.py` is empty.

## Head

`e0c7dee918298afb52cd445e11afd26ccd383414` merges `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) into `74bb3f4484a45d389aae579eea9073716f005eff` (which swapped the trailing B4 and B3 sections in `tests/features_plan.py` atop `f85ed8728a5ac3fc41766ea3ab86f9509a6382c6`).

e0c7dee918298afb52cd445e11afd26ccd383414

## Mutation proof

Individual mutant kills and full seam proofs were verified across the four verdicted constituent branches (`54b445424b99`, `357f5fc2d8ac`, `8e3ccf61a700`, `adc4d7edbfd9`). At the merged head `e0c7dee918298afb52cd445e11afd26ccd383414` (merged cleanly with `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253`):

- `tests/mutation_table.py --scope changed --base origin/main`: `18 unpinned site(s) of 11802 candidate sites, 254 at the ratchet base 9b4f4fb45d4dd7417371791391c03f9001b3b253; the ledger agrees with the deterministic inventory`, `MUTATION TABLE PASSED (empty scope)`.
- `tests/mutation_table.py --routing`: `MUTATION ROUTING @2026-12-27: 8 open, 0 routed, 8 unrouted (0 past 3 d), 61 gap, 0 gap unowned, 0 gap past due`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (0 budget raises).
- `tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED`.
- `tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; all 6 FFZ checks from `tests/entities.py` (`ffz_live`, `ffz_manifest`, `ffz_span_null`, `ffz_lines_null`, `ffz_seam_null`, `ffz_copy_null`) passed.
- `py_compile` passed on all 8 modified test files (`tests/features_actuation.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/open_meteo.py`).
- `tools/audit/seat/ref_privacy.py --check`: `0 refused`; `tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
- `tests/features_plan.py`: stopped before completion on heavily contended build host; GitHub CI runs it on the pull request.

## Null control

At `origin/main` (`9b4f4fb45d4d`), `tests/mutation_survivors.json` holds 218 open entries and `tests/mutation_table.py` reports 254 unpinned sites of 11802. At the merged head `e0c7dee918298afb52cd445e11afd26ccd383414`, open survivors drop to 8, unpinned sites drop to 18 of 11802, `tests/structure.py` passes, `tests/closure.py no-copies` passes, `tests/guard_pins.py` passes all 658 checks, `tests/env_drift.py --claims-only origin/main` passes, and `dev/audit/harnesses/features_freeze.py --check` holds with 0 refusals.

## Figures

none

## Red checks

- `tests / fast (3.14, 1/4)` (at `f85ed8728a5a`, run `52109967760`, job `161132300579`; green at `74bb3f4484a4`, job `161213298711`): `tests/entities.py` (`ffz_copy_null`, `null control (copy)`) failed 1 of 3401 checks because merging B3 and B4 into `tests/features_plan.py` placed the single-module `R12-SURV-b3-tariff` span second-to-last ahead of the 3-module `R12-SURV-B4` span, creating a 1-vs-1 seam tie when `_PaCoord` was planted so `features_freeze.py` emitted `seam: tests/features_plan.py holds span 'R12-SURV-b3-tariff...'` beside the copy refusal. Fixed in `74bb3f4484a4` by ordering the 3-module B4 span before the single-module B3 tariff span (verified at `74bb3f4484a4` in CI and at `e0c7dee91829` across all 6 `ffz_*` checks). Process state `(b)`: `tests/entities.py` already runs `ffz_copy_null` locally in ~5 s standing cost when `tests/features_*.py` is edited (vs ~21 min CI run), and the 4-way batch assembly ran `features_freeze.py --check` without `tests/entities.py`; existing detector (`tests/entities.py`, 0 new standing cost) already covers it when run.
- `tests / coverage-ratchet` (at `f85ed8728a5a`, run `52109967760`, job `161166867689`; green at `74bb3f4484a4`, job `161238067079`): `tests / coverage` (`161132300477`, `12:46:21Z -> 14:16:37Z`, before `#4947` landed on `main`) hit its 90-minute GitHub Actions timeout and was cancelled mid-suite, uploading an incomplete `coverage-json` artifact (`17980457491`) missing coverage from unrun scripts (`config_flow.py 94.60 % < 100.0 %` and 15 modules `< 95.0 %`). Passed green at `74bb3f4484a4` (`tests / coverage` `161213298702`, `tests / coverage-ratchet` `161238067079`), and `e0c7dee91829` merges `origin/main` (`9b4f4fb45d4d`, containing `#4947`, which cut full coverage runtime to ~49 min). Process state `(d)`: pre-`#4947` full-suite runtime exceeded the 90-minute hosted runner cap under contention; no cheaper local detector exists (`cost(local full coverage) >= 50 min` per PR vs rare hosted timeout remediated by `#4947`; no countermeasure).
- `tests / nightly-status` (at `f85ed8728a5a` job `161131181551` and `74bb3f4484a4` job `161212453787`): main-state reporter (owed here because this diff touches `tests/mutation_survivors.json` in `REPORTER_INPUTS`) reporting scheduled nightly run `52033890447` (`2026-12-27T00:49:32Z` on `main` `aa618b5`, before `#4947`), where `slow` failed `cycle_cost` on `install-away.json` (`cpu_ratio 1136 > 1065`, `loop_cpu_ratio 0.285 > 0.2503`) and `synthetic-dhw-only.json` (`loop_cpu_ratio 0.2018 > 0.1838`). Unrelated to this PR's zero-production test/ledger diff; remediated on `main` (`9b4f4fb45d4d`) by PR `#4947` and owned by `main`'s next `nightly.yml` run (not a branch defect; no cheaper branch detector exists).
- `code-scanning alert 89 (py/redos)`: pre-existing open CodeQL alert on `refs/heads/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex, created `2026-12-26T03:39:01Z`); this branch does not touch `dev/audit/harnesses/mutant_guard.py` (external to this diff; no cheaper branch detector applies).
- `code-scanning alert 90 (py/redos)`: pre-existing open CodeQL alert on `refs/heads/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex, created `2026-12-26T03:39:01Z`); this branch does not touch `dev/audit/harnesses/mutant_guard.py` (external to this diff; no cheaper branch detector applies).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
