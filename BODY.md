Round 5 repair for PR #4809 (`fix/r12-seam-money-tariff`, group `R12-SEAM-money-tariff`), building on R4 head `eb0e37a0bf94e18d2268cc99d253b2efc9058a43` (descendant of PR #4809 R3 head `8b2ac2127f1a441c00908070c3539cce4f75722e`) and merging `origin/main` (`321b384aaaa8dd2936f530dabf43afe4ca633abe`) cleanly.

Closes #4653, Closes #4663, Closes #4659, Closes #4692, Closes #4665, Closes #4439, Closes #4725, Closes #4489, Closes #4502.

Summary of Round 5 changes:
- Merged `origin/main` (`321b384aaaa8dd2936f530dabf43afe4ca633abe`, `VERSION` `11.0.2`) into R4 `eb0e37a0bf94e18d2268cc99d253b2efc9058a43`, resolving both EOF append conflicts by keeping both sections intact in `tests/features_inputs.py` (`#4502` and `R12-SEAM-learners-sysid`) and `tests/features_plan.py` (`#4439`/`#4502` and `R12-SEAM-solver-publish`). Verified zero symbol overlaps between merged sections and zero conflict markers.
- Ledger-merged `tests/structure_budgets.json` (`class_excess_loc=16345`, `max_class_loc=7404`, `module_excess_loc=21501`, `in_function_copies=8`) and `tests/closures.json` (`r12_capacity_envelope_roundtrip.py` and `r12_capacity_envelope_solve.py` kept in the inert-read sets).
- Preserved all R4 fixes to R3's 4 blockers: `log_held` latching in `price_model.py::_keep_plausible_rows` (`owner=self.entry` in `coordinator._fetch_tibber_prices`), `tariff.py::_tie_blend` registered in `tests/entities.py` `peak_tie_rule` owners, `#216` clock freeze and `#2233` post-coverage clock advance in `tests/features.py`, and the two updated `price_model.py` mutant pins (`5aea2c2f`, `e1aa724c`).
- Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`) have zero diff lines against `origin/main` (`321b384aaaa8`).

## Re-cut

Merges `origin/main` (`321b384aaaa8dd2936f530dabf43afe4ca633abe`) onto R4 `eb0e37a0bf94e18d2268cc99d253b2efc9058a43` to clear PR #4809's `DIRTY` state while carrying every R4 blocker fix; all figures below are re-measured at `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa`.

## Head

`5a1cfc728d4642a886ebaa362dc0d7f19a9df6cc` adds one commit to `0b5224e6820b6ad7af51e613b21e6b2e94566a94`: `tests/features_frozen_budgets.json` `lines` re-recorded down from 106226 to 106221, the measured length of `tests/features.py` on this branch.

`0b5224e6820b6ad7af51e613b21e6b2e94566a94` merges the authored code head `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa` and then merges origin/main `a8912b4682` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head, and then adds one commit containing only this PR's own row, `dev/programme/delivery/4809.md`.

`26a9a56e593ff6209cfd5f3e48cdbf03c40a622b` merges the authored code head `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa` and then merges origin/main `a8912b4682` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head, and then adds one commit containing only this PR's own row, `dev/programme/delivery/4809.md`.

cf147ef9345a048ed7c14a679e4fbbcdfbe377fa

## Mutation proof

Checks executed at `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa`:
- Inherited R4 `--pin-killed` pins (verified present in tree vs `origin/main`): `tests/mutation_ledger/killed_by/price_model.py/apply_price_adjustments.RETURN_DEL.5aea2c2f.json` (replaces stale `371fa519`) and `tests/mutation_ledger/killed_by/price_model.py/_keep_plausible_rows.CMP_BOUND.e1aa724c.json`, plus the 13 `features_cycle.py` pins from R3 `8b2ac2127f`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 614 GUARD PIN CHECKS PASSED` (up from 606 after merging `origin/main`'s `#4717` checks).
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 6 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 170 FEATURE CHECKS (inputs) PASSED` (both `#4502` and `R12-SEAM-learners-sysid`).
- Exact `tests/entities.py` `P2 owners` block (`3783:4733`): `ALL 33 P2 owners PASSED` (including `peak_tie_rule`).
- Exact `tests/entities.py` `R10/R11` barrier block (`47981:48683`): `ALL 3 R10/R11 PASSED` (`R10 N-no-expiry barrier`, `R10 N-log-flood barrier`, `R11 N-log-flood barrier reach`).
- Exact `tests/features_plan.py` money-tariff block (`7907:8249`): `ALL 13 PLAN money-tariff PASSED` (`#4439`, `#4725`, `#4665`, `#4663`, `#4659`, `#4692`, `#4502`).
- Exact `tests/features.py` `#216` block (`31171:31300`): `3/3` passed including `recovery after five failures reports 'after 5 failed cycle(s)' once (#216)` (`recovery: [(20, 'Tibber prices recovered after 5 failed cycle(s)'), (10, 'Fetched 1 price entries')]`, `cycles: 0`).
- Exact `tests/features.py` `#2233` block (`85286:85305`, `85551:85640`): `3/3` passed including `#2233: an HTTP 200 with empty days fails the fetch and keeps the 96 held rows; the good fetch before it (null control) succeeds`.

## Null control

- `log_held` (`price_model.py::_keep_plausible_rows`): clean fetch (`dropped == 0`) emits 0 warnings; repeated bad rows emit `[WARNING, INFO, WARNING]` across bad, bad, clean, bad; repeated bad-quarter / good-hourly fallback emits `1` warning.
- `peak_tie_rule`: `tests/entities.py` `P2 owners` confirmed the rule is live and all three `_PEAK_TIE_BAND` loaders (`tariff.py::_plateau_aware_topk_sum`, `tariff.py::_plateau_aware_topk_sum_batch`, `tariff.py::_tie_blend`) match the owner list; `tests/entities.py` `R10/R11` passed with `_keep_plausible_rows` having `0` unlatched warnings and `1` `log_held` call.
- `#216`: five HTTP-500 polls log `1` `ERROR` and count `5` outage cycles; recovery at `2026-09-02T00:30:00Z` satisfies `covers_now` and logs `Tibber prices recovered after 5 failed cycle(s)` once.
- `#2233`: good fetch at `_fd_mid + 1h` succeeds with `96` held rows; empty-days fetch at `_fd_mid + 26h` (past coverage window) fails, keeps `96` held rows, and increments `_tibber_outage_cycles` to `1`.
- `#4439` / `#4725` / `#4665` / `#4663` / `#4502`: decimal commas stay intact within chunks (`#4439`), `distinct_days=False` returns no `today_peak` override (`#4663`), clean unitless VND rows stay intact while `1e300` is dropped (`#4502`).
- `tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.

## Figures

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16345`, `duplication_copies=3`, `functions_cc_over_15=25`, `in_function_copies=8`, `max_class_loc=7404`, `module_excess_loc=21501`, `seam_cut_total=416`).
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +1.5548 IMPROVES` (`duplication_copies 9 -> 8`, `coord_footprint 2515 -> 2506`, `private_cross_module 7 -> 6`).
- `python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 614 GUARD PIN CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 6 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 170 FEATURE CHECKS (inputs) PASSED`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `wc -l tests/features.py`: `106221` (`<= 106226` in `tests/features_frozen_budgets.json`).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `python3 tools/audit/seat/ref_privacy.py --check --ref HEAD`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 1384 line(s) added since 321b384aaaa8 judged, 0 refused`.
- `python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: 60 unpinned site(s) the diff adds -- a warning; the body owes each a line under ## Unpinned sites`, `CI PREDICT: no closures, fast, governance or instrument red predicted against 321b384aaaa8 (a data-file read is not seen)`.
- `python3 tests/closure.py select --diff 321b384aaaa8dd2936f530dabf43afe4ca633abe`: `MODE: SCOPED -- 38 script(s) run, 6 scoped out.` (50 changed files).
- `git diff --name-only origin/main -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt`: empty (0 protected files touched).
- `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/synthetic-dhw-only.json` (with `cProfile`): `_async_update_data` `30.2312 s` across 48 cycles; all added functions combined (`covers_now` `0.0265 s`, `_keep_plausible_rows` `0.0104 s`, `declared_currency` `0.0049 s`, `today_peak` `0.0012 s`, `price_bound` `0.0004 s`, `money_scale` `0.0002 s`) total `0.0436 s` (`0.14%`).

## Red checks

- `tests / fast (3.14, 2/4)` (`tests/entities.py`): run `51138788411` job `157930854677` at `0b5224e682` failed `null control (laundering)` (`1 of 3254 ENTITY CHECKS FAILED`). Cause: this branch shrank the frozen `tests/features.py` from 106225 to 106221 lines while `tests/features_frozen_budgets.json` kept `lines: 106226`; the check appends a two-line plant (106223) and expects the re-recorded manifest to read as a `lines` raise, which the slack hid. Fixed at `5a1cfc728d` by re-recording `lines` down to 106221; `budget_raise_gate.file_raises` on the planted re-record now reports `lines: 106221 -> 106223`. Cheaper detector: comparing `wc -l tests/features.py` against the manifest `lines` after any edit to the frozen script.
- `tests / mutation` (run `51138788411`, job `157929599556`): refuses only unpinned sites (710 against 654 at ratchet base `d7de0b05fb`, 62 added by the diff); no survivor is listed. Per `ci-autofix.md` this is the `mutation-autofix` bot's repair on the PR branch, not duplicated here.
- `tests / fast (3.14, 1/4)` (`tests/entities.py`): R3 `8b2ac2127f` failed `R10 N-log-flood barrier` (`price_model.py::_keep_plausible_rows`), `P2 owners: peak_tie_rule` (`tariff.py::_tie_blend`), and the cascading P2 null-control check. Both causes were fixed in R4 `eb0e37a0bf` and re-verified at `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa` (`ALL 33 P2 owners PASSED`, `ALL 3 R10/R11 PASSED`). Cheaper detector: running the AST-based P2 owner and R10/R11 barrier checks from `tests/entities.py` locally catches both without waiting on the full `fast 1/4` CI shard.
- `tests / fast (3.14, 3/4)` (`tests/features.py`): R3 `8b2ac2127f` failed `#216` recovery (`covers_now` against unfrozen clock) and `#2233` empty days (double-freeze bridged the second fetch). Both were fixed in R4 `eb0e37a0bf` and re-verified at `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa` (`#216` 3/3 passed, `#2233` 3/3 passed, `features_freeze.py --check` `HOLDS`). Cheaper detector: running the extracted `#216`/`#2233` checks and `features_freeze.py --check` locally catches both in seconds.
- `tests / mutation`: R3 `8b2ac2127f` refused 651 unpinned sites against 594 at ratchet base `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (63 added by the diff). R4 replaced stale `371fa519` with `apply_price_adjustments.RETURN_DEL.5aea2c2f` and pinned `_keep_plausible_rows.CMP_BOUND.e1aa724c` via `tests/features_cycle.py`; at `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa`, `tools/pr/ci_predict.py --base origin/main` reports `60` added unpinned sites (listed below under `## Unpinned sites`). Cheaper detector: `tools/pr/ci_predict.py --base origin/main` enumerates every unpinned site before push.
- `tests / mutation-autofix`: R3 run `50911436136` failed with `skip-measure-failed` because all 12 `tests / mutation-pins` shards ran against `8b2ac2127f`'s red `tests/entities.py` baseline (`peak_tie_rule` and `R10 N-log-flood barrier`). With R4's fixes merged into R5, `mutation-pins` receives a green baseline and can pin killed sites from the 60 listed under `## Unpinned sites`. Cheaper detector: verifying `tests/entities.py` `P2 owners` and `R10/R11` barriers before push avoids launching doomed pin shards.
- `tests / replay`: R3 run `50911436136` failed `synthetic-dhw-only.json: cycle_cost` (`cpu_ratio 2.3292` confirm / `2.3666` initial vs `ref31` class budget `2.2742`, `ref_ms 30.71`/`31.21`). Comparator: PR #4817 run `51038984756` (without this PR) also ran on `ref31` (`ref_ms 31.00`) and measured `cpu_ratio 2.2607` (0.6% below `2.2742`). At `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa`, `cProfile` over `tests/replay.py --one tests/replay/synthetic-dhw-only.json` attributes `0.0436 s` total (`0.14%` of `30.2312 s` in `_async_update_data`) to all new functions added by this PR, well below the `+3.0%` delta between `2.3292` and `2.2607`. No cheaper static detector exists for runner-class variance near the `ref31` ceiling (CI's replay lane already runs the 1x confirmation re-measure).
- `tests / nightly-status`: non-required check inherited red from `main` (`mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)` in the last verification dispatch); outside this PR's diff; no cheaper PR-local detector exists because it reads the scheduled nightly dispatch status.
- `tests / typing`: earlier PR #4809 commit `24dbb3def6` (run `50878425757`, job `157047928963`) failed `tests/typing_ruler.py --mypy` on `errors did not grow [recorded 0, measured 1 (+1)]` and `by_code[no-any-return] did not grow [recorded 0, measured 1 (+1)]`; fixed in R3 `8b2ac2127f` (where `tests / typing` passed green in run `50911436136`) and preserved in R5 `cf147ef934`. Cheaper detector: running `$HPO_TYPING_PYTHON tests/typing_ruler.py --mypy` locally (~14 s) catches mypy regressions before push.
- `gate`: red on R3 because `tests / mutation`, `tests / mutation-autofix`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 3/4)`, and `tests / replay` were red; each unit is answered above.

## Forward-carry

`none`

## Friction

`none`

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:9032 GUARD_OFF` — pending CI mutation-autofix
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

