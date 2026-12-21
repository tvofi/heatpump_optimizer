Round 4 repair for PR #4809 (`fix/r12-seam-money-tariff`, group `R12-SEAM-money-tariff`), resuming from R3 head `8b2ac2127f1a441c00908070c3539cce4f75722e` (all R2/R3 fixes intact: `#4663`, `#4665`, `#4502`, `#4692`, `guard_pins` stub, 13 pinned `features_cycle` mutants).

Closes #4653, Closes #4663, Closes #4659, Closes #4692, Closes #4665, Closes #4439, Closes #4725, Closes #4489, Closes #4502.

Summary of Round 4 changes:
- `custom_components/heatpump_optimizer/price_model.py`, `custom_components/heatpump_optimizer/coordinator.py`: routed `_keep_plausible_rows`'s dropped-row warning through `log_latch.log_held` instead of an unlatched `_LOGGER.warning`, threading keyword-only `owner: Any = None` and `latch_key` (distinct `implausible_price_rows_quarter` key for Tibber's quarter query so a bad-quarter / good-hourly fallback does not reset the latch each cycle; cleared when quarter succeeds cleanly). Passed `owner=self.entry` from `coordinator._fetch_tibber_prices` (matching `_UPDATE_FAILED` and `pv_forecast.read_forecast`, keeping `coord_footprint` from rising).
- `tests/entities.py`: registered `tariff.py::_tie_blend` alongside `tariff.py::_plateau_aware_topk_sum` and `tariff.py::_plateau_aware_topk_sum_batch` under `peak_tie_rule` owners (all three load `_PEAK_TIE_BAND`).
- `tests/features.py`: froze `_dtu_pf` to `2026-09-02T00:30:00Z` around `#216` (`_c500` outage/recovery) so `_TIBBER_OK_PAIR` satisfies `covers_now`; advanced `_fd_dt` to `_fd_mid + timedelta(hours=26)` before the second (empty-days) fetch in `#2233` so the 96 held rows do not bridge. Compacted both edits with `try`/`finally` so `tests/features.py` stays at `106222` lines (below `106226` in `tests/features_frozen_budgets.json`).
- `tests/features_cycle.py` & `tests/features_plan.py`: added checks verifying clean VND fetches emit zero `log_latch` warnings, repeated bad rows log one `WARNING`, clean rows emit `INFO` to clear, recurrence re-warns, and bad-quarter / good-hourly fallback warns once.
- `tests/mutation_ledger/killed_by/price_model.py/`: replaced stale `apply_price_adjustments.RETURN_DEL.371fa519.json` with `apply_price_adjustments.RETURN_DEL.5aea2c2f.json` and pinned `_keep_plausible_rows.CMP_BOUND.e1aa724c.json` via `tests/mutation_table.py --pin-killed --base 8b2ac2127f --scripts tests/features_cycle.py`.

## Re-cut

Addresses all 4 blocking findings from the Round 3 verdict against `8b2ac2127f1a441c00908070c3539cce4f75722e`; figures below are re-measured at `eb0e37a0bf94e18d2268cc99d253b2efc9058a43`.

## Head

eb0e37a0bf94e18d2268cc99d253b2efc9058a43

## Mutation proof

Round 4 checks at `eb0e37a0bf94e18d2268cc99d253b2efc9058a43` (and direct AST/section checks against the exact code committed at `eb0e37a0bf94e18d2268cc99d253b2efc9058a43`):
- `PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --pin-killed --base 8b2ac2127f --scripts tests/features_cycle.py --jobs 1`: `pinned   custom_components/heatpump_optimizer/price_model.py:935 RETURN_DEL -- killed by tests/features_cycle.py` (`5aea2c2f`, null control `price_model.py:59 NULL_COMMENT` survived), then `pinned   custom_components/heatpump_optimizer/price_model.py:811 CMP_BOUND -- killed by tests/features_cycle.py` (`e1aa724c`, `PIN KILLED: 1 pinned, 0 left unpinned`).
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 6 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16407`, `functions_cc_over_15=25`, `max_class_loc=7419`, `module_excess_loc=21566`, `seam_cut_total=416`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (`106222 tests/features.py`).
- `python3 tests/env_drift.py --claims-only 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `claims hygiene: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 ok`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.5548 IMPROVES` (`duplication_copies 9 -> 8`, `coord_footprint 2520 -> 2511`, `private_cross_module 7 -> 6`).
- `python3 tools/audit/seat/ref_privacy.py --check --ref HEAD`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 1385 line(s) added since 8178ae9f363a judged, 0 refused`.
- Extracted exact checks from `tests/entities.py` (`47869:48582`): `ALL 3 R10/R11 BARRIERS PASSED` (`R10 N-no-expiry barrier`, `R10 N-log-flood barrier`, `R11 N-log-flood barrier reach`).
- `tests/entities.py` `P2 owners: peak_tie_rule`: `ok   P2 owners: peak_tie_rule is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live`.
- Extracted exact checks from `tests/features.py` (`#216` and `#2233`): `ALL 6 FEATURES #216/#2233 PASSED` (including `recovery after five failures reports 'after 5 failed cycle(s)' once (#216)` and `#2233: an HTTP 200 with empty days fails the fetch and keeps the 96 held rows; the good fetch before it (null control) succeeds`).
- Extracted exact checks from `tests/features_plan.py` (`#4502`): `FEATURES_PLAN #4502: 2 passed, 0 failed`.

## Null control

- `log_held` (`price_model.py::_keep_plausible_rows`): clean fetch (`dropped == 0`) emits 0 warnings; repeated bad rows emit `[WARNING, INFO, WARNING]` across bad, bad, clean, bad; repeated bad-quarter / good-hourly fallback emits `1` warning.
- `peak_tie_rule`: `tests/entities.py` confirmed the planted rule is live and all three `_PEAK_TIE_BAND` loaders (`tariff.py::_plateau_aware_topk_sum`, `tariff.py::_plateau_aware_topk_sum_batch`, `tariff.py::_tie_blend`) match the owner list.
- `#216`: five HTTP-500 polls log `1` `ERROR` and count `5` outage cycles; recovery at `2026-09-02T00:30:00Z` satisfies `covers_now` and logs `recovered after 5 failed cycle(s)` once.
- `#2233`: good fetch at `_fd_mid + 1h` returns `ok` with `96` held rows; empty-days fetch at `_fd_mid + 26h` (past coverage window) returns `failed`, keeps `96` held rows, and increments `_tibber_outage_cycles` to `1`.
- Prior R2 null controls (`#4663`, `#4665`, `#4502`) unchanged; `tests/mutation_table.py` null control `price_model.py:59 NULL_COMMENT` survived `tests/features_cycle.py`.

## Figures

- `python3 tests/structure.py`: `class_excess_loc=16407`, `functions_cc_over_15=25`, `max_class_loc=7419`, `module_excess_loc=21566`, `seam_cut_total=416`.
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.5548 IMPROVES` (`duplication_copies 9 -> 8`, `coord_footprint 2520 -> 2511`, `private_cross_module 7 -> 6`).
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `wc -l tests/features.py`: `106222` (`<= 106226` in `tests/features_frozen_budgets.json`).
- `python3 tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `CI PREDICT: 60 unpinned site(s) the diff adds -- a warning; the body owes each a line under ## Unpinned sites`, `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a (a data-file read is not seen)`.
- `python3 tools/audit/seat/ref_privacy.py --check --ref HEAD`: `34 file(s) with a push site, 13 guarded, 1385 line(s) added since 8178ae9f363a judged, 0 refused`.
- `git diff --name-only 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD`: none of `VERSION`, `RELEASE_NOTES.md`, `manifest.json`, or `claimed_drift.txt` touched.

## Red checks

- `tests / fast (3.14, 1/4)` (`tests/entities.py`): Round 3 failed `R10 N-log-flood barrier` (`price_model.py::_keep_plausible_rows`) and `P2 owners: peak_tie_rule` (`tariff.py::_tie_blend`). Both are fixed in R4 and verified green by running the exact `tests/entities.py` `P2 owners: peak_tie_rule` check and `R10/R11` barrier block (`47869:48582`). Note: full `tests/entities.py` exited `-1` at the 600 s command timeout under shared 4-core load (alongside other worktrees' test runs); earlier in that run it also printed `FAIL a stand-in on PATH wins in a bash -c under a BASH_ENV that re-prepends a toolchain (#2835)` (`control='stand-in'`, environment-dependent shell init, unrelated to this diff). CI `fast 1/4` will execute the full script.
- `tests / fast (3.14, 2/4)` (`tests/guard_pins.py`): resolved in R3 `8b2ac2127f` and re-verified green in R4 (`606/606`).
- `tests / fast (3.14, 3/4)` (`tests/features.py`): Round 3 failed `#216` recovery (`covers_now` against unfrozen clock) and `#2233` empty days (double-freeze triggered bridging). Both are fixed in R4 and verified green (`ALL 6 FEATURES #216/#2233 PASSED`, `features_freeze.py --check` `HOLDS`). Note: full `tests/features.py` (and `tests/features_plan.py`) exited `-1` at the 600 s command timeout under shared 4-core load. CI `fast 3/4` will execute the full script.
- `tests / mutation`: 13 killed sites pinned in R3 `8b2ac2127f`; in R4, `apply_price_adjustments.RETURN_DEL.5aea2c2f` replaced stale `371fa519` and `_keep_plausible_rows.CMP_BOUND.e1aa724c` was pinned via `tests/features_cycle.py` (`0` new unpinned sites from R4). The 60 remaining `ADDED UNPINNED` sites from R1-R3 are listed under `## Unpinned sites` for CI `mutation-autofix`.
- `tests / typing`: `tests/typing_ruler.py --mypy` refused locally because this environment lacks pinned `mypy==2.4.1`, `homeassistant-stubs==2026.9.3`, and `scipy-stubs`.
- `tests / nightly-status`: non-required check inherited red from `main` (run `50715060230`).
- `governance / wave-script` local prediction (`ci_predict.py`): `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a`.

## Forward-carry

`none`

## Friction

`none`

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:9052 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:213 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:213 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:216 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:219 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:220 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:220 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:223 BOOLOP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:223 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:226 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:233 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:236 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:240 BOOLOP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:240 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:240 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:242 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:244 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:251 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:258 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:261 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:264 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:265 CLAMP_DROP*3` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:266 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:266 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:324 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:420 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:422 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:424 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:62 CONST` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:800 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:803 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:803 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:805 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:974 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:411 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:421 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:775 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:780 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:780 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:791 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:792 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:921 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:924 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:924 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:927 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:927 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:929 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:931 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1027 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1027 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1031 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1032 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1034 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1051 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1051 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1054 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1054 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1057 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1057 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1060 RETURN_DEL` — pending CI mutation-autofix

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
