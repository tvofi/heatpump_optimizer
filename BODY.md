Round 6 repair for PR #4809 (`fix/r12-seam-money-tariff`, group `R12-SEAM-money-tariff`), building on the PR head `ffe2a716c7916e1b6e0acd80f987ca93f44323a1` (the pin commit of `mutation-autofix`).

Closes #4653, Closes #4663, Closes #4659, Closes #4692, Closes #4665, Closes #4439, Closes #4725, Closes #4489, Closes #4502.

Summary of Round 6 changes:
- Merged `origin/main` twice, the second time up to `3938f8d7d18771a3200b4f18f1765b1f9e280caf` (`VERSION` `11.0.5`). In `tests/features_inputs.py` both appended blocks stay. In `coordinator._fetch_tibber_prices` this PR's coverage check becomes an `elif` of main's returning path. The #216 outage check in `tests/features.py` keeps this PR's frozen clock and takes main's 0-ERROR rule (#4468); `tests/features_frozen_budgets.json` `lines` is its measured 106220. No other line either side added is missing, and none either side deleted is back.
- Removed guards whose mutants no input can tell apart, so the 63 open mutation sites became 43: `FeeRule.coverage` clamps each local day instead of stepping with a no-progress break, `_segment_covered_seconds` halves a segment around a UTC offset change, `GridFeeSchedule.interval_fee` lets an empty rule list sum to the fixed fee, `_tie_blend`'s weight alone selects the smooth top-k in both twins, and `_window_thresholds` takes the larger of the two thresholds without early returns.
- Added 11 value checks to `tests/guard_pins.py` and pinned all 43 with them; the coverage check's new line is the 44th, pinned by `tests/features_cycle.py`. The three reported survivors (`price_model.py:62 CONST`, `price_model.py:805 CLAMP_DROP`, `grid_fee.py:220 CMP_BOUND`): the first two are killed, the third's line no longer exists.
- No golden claim: the claim files are byte-identical to `origin/main`.

## Re-cut

Replaces the round 5 text. Every figure below is taken at the head named in `## Head`, or names its own tree.

## Head

070ed147f9193046e69a888821e1e9dcb9903e9d

merges `origin/main` `3938f8d7d18771a3200b4f18f1765b1f9e280caf` and the PR head `ffe2a716c7`. Its tree is the one of `135e327202`: of the 11 rows that pin commit added, eight name a site this branch pins too and keep this branch's row, and three name lines that are gone.

## Mutation proof

- `python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 3 --timeout 200 --scripts tests/guard_pins.py`, before the clamp change below: `PIN KILLED: 45 pinned, 0 left unpinned`; null control `coordinator.py:414 NULL_COMMENT survived tests/guard_pins.py`. Two of the 45 were clamp sites in `_tie_blend` that its present form does not generate.
- The same command with `--scripts tests/features_cycle.py` after the second merge: `PIN KILLED: 1 pinned, 0 left unpinned`.
- After the last edit to `tariff.py`, the 16 pinned sites of `_tie_blend`, `_plateau_aware_topk_sum`, its batch twin, `_window_thresholds`, `_logistic_weights` and `_rows_with_positive` were driven again with `tests/guard_pins.py`: 16 killed, unmutated baseline exit 0.
- `price_model.py:62 CONST` changes what a user sees: a 1000.5 to 2000 SEK/kWh row would be planned on. The check drives both ingress paths at 1000, -1000, 1000.5 and -1500.
- `price_model.py:805 CLAMP_DROP` changes the logged warning, which would name 0 as the largest refused magnitude. The check reads the latched text for refused rows of -7000 and 3000.
- `grid_fee.py:220 CMP_BOUND` was equivalent: at `seg_end == cur` the loop had already ended, or covered nothing. The line and its loop are gone; its replacement, `lo < hi` in `FeeRule.coverage`, is killed by an interval that ends on a midnight UTC offset change (America/Santiago, 2026-09-06).

## Null control

- Old against new implementation, same inputs: `peak_cost_batch` 73437 random batches (5467380 rows, 48 to 192 steps, tied and untied, with and without a peak today) and `peak_cost_smooth` on one row of each, 0 differing bits; `_window_thresholds` 5000 cases with short day lists and an infinite threshold, 0 differing bits.
- `FeeRule.coverage`, 30000 random intervals over naive, UTC and five IANA zones around their 2026 offset changes, rules built by `parse_rules`: 20 differ, by at most 1.9e-15, which is rounding in the halved segments. Hand-built rules holding two overlapping hour ranges differ by up to 0.25 on an offset-change day, where both forms count the overlap twice; `parse_rules` refuses a second range (`Two time ranges in ...`).
- The new checks answer both ways: each holds accepted and refused inputs side by side, and the comment-only mutant leaves `tests/guard_pins.py` green.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: exit 0, 83s.
- `PYTHONPATH=tests/hastub python3 tests/assistant.py`: exit 0, 4s.
- `PYTHONPATH=tests/hastub python3 tests/backtest.py`: exit 0, 116s.
- `PYTHONPATH=tests/hastub python3 tests/block_duty.py`: exit 0, 20s.
- `PYTHONPATH=tests/hastub python3 tests/boost_drift_replay.py`: exit 0, 489s.
- `PYTHONPATH=tests/hastub python3 tests/boost_duration.py`: exit 0, 1s.
- `PYTHONPATH=tests/hastub node tests/card.mjs`: exit 0, 206s.
- `PYTHONPATH=tests/hastub node tests/card_drift.mjs`: exit 0, 7s.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: exit 1, 99s.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: exit 0, 36s.
- `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`: exit 0, 166s.
- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: exit 0, 2s.
- `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`: exit 0, 3s.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: exit 0, 289s.
- `PYTHONPATH=tests/hastub python3 tests/edge.py`: exit 0, 67s.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: exit 0, 1383s.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py` in drift mode against the merge base: exit 0, 443s.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: exit 0, 1625s.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: exit 0, 5s.
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: exit 0, 1s.
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: exit 0, 1s.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: exit 0, 55s.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: exit 0, 47s.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: exit 0, 1142s.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: exit 0, 106s.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: exit 0, 169s.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: exit 0, 20s.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: exit 0, 255s.
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`: exit 0, 15s.
- `PYTHONPATH=tests/hastub python3 tests/optimality.py`: exit 0, 409s.
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py`: exit 0, 1s.
- `PYTHONPATH=tests/hastub python3 tests/solar_alignment.py`: exit 0, 1s.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: exit 0, 47s.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: exit 0, 31s.
- `PYTHONPATH=tests/hastub python3 tests/validate.py`: exit 0, 45s.
- `PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`: exit 0, 1s.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- The runs above are at `05fa2e2292`, whose only later change to a non-test file is one type annotation in `tariff.py`; `tests/typing_ruler.py` failed there on the missing annotation and passes at `135e327202`, whose tree this head carries unchanged.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +1.7154 IMPROVES`.
- `python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 tools/pr/ci_predict.py --base origin/main`: no unpinned site listed; `no closures, fast, governance or instrument red predicted against 3938f8d7d187`.
- `python3 tests/closure.py select --diff 3938f8d7d18771a3200b4f18f1765b1f9e280caf`: `MODE: SCOPED -- 38 script(s) run, 6 scoped out.`
- Cost, at `e7dcad0af3` against its merge commit without these edits: inside a full `tests/stress.py` sweep run side by side, `peak_cost_batch` took 11.14 s over 38469 calls against 11.81 s over 38217 before the change, `peak_cost_smooth` 0.09 s against 0.09 s, the whole process 208.2 s against 210.5 s. A billed peak today that is below the threshold costs `_window_thresholds` 4.3 us where an early return cost 0.1 us; one quarter's `FeeRule.coverage` costs 9.0 us against 7.1 us.
- `PYTHONPATH=tests/hastub python3 tests/stress.py`: `1 of 133 STRESS CHECKS FAILED`, the sweep's CPU budget, on an Intel Xeon at 2.10 GHz. It is red there without this PR: run side by side, main `733cc7fc7f` 71.14x, the old head `097cb2dfce` 69.82x and this branch at `e7dcad0af3` (before the second merge) 71.78x, against the 68.54x budget. The other 132 checks pass; CI's runner decides this one.
- `git diff --name-only 3938f8d7d18771a3200b4f18f1765b1f9e280caf...HEAD -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden`: empty.

## Red checks

- `tests / mutation` and `tests / mutation-autofix` (run `51181914135` at `097cb2dfce`): 63 added sites were unpinned and two shards named survivors. All added sites are pinned at this head. Cheaper detector: `tests/mutation_table.py --pin-killed --scripts <the seam's fast script>` before the handoff, about four minutes here.
- `tests / mutation-pins` shards 3, 4 and 7 to 11 (same run): `skip-measure-failed`. In the pin lane a site that survives every shared driver settles `tests/stress.py`; if that baseline is red, `mutation_table.py` returns before its `PIN KILLED:` line, and the shard reports nothing, its kills included. `tests/stress.py` is red on its CPU budget on the box used here at main itself (figures above), which fits shards 1 and 2, without a survivor, having measured. Shards 5 and 6 did report survivors, so in CI it would have to depend on the runner. The job logs could not be read from here: for CI this is an inference, not an observation. The cloud repeats of shards 7 to 12 are a separate cause: their containers restarted mid-run (their `FAIL.md`). Ruled out at `097cb2dfce`: all 20 other shared drivers run have a green traced baseline within their bound, no step reached its 340-minute limit, and the flat-price 1z valved oracle was not in that tree (#4835 merged later; here it reads sav=1.6533, buf=26.60->48.23 and holds). With no site left unpinned the lane has nothing to drive.
- `python3 tests/class_ratchet.py` at this head: `FAIL N-swallowed-failure: seams_not_carried_not_narrow_parse=56 above its recorded 54 (#3784)`. Inherited: `tools/audit/classes/n_swallowed_failure.py` reads 56 on main `3938f8d7d1` alone, with the same seams by file, function and kind, and no counted line comes from this branch. The record is main's to repair; this branch leaves it. Cheaper detector: that enumerator on main after a merge, seconds.
- `governance / wave-script` (run `51297851093` at `ffe2a716c7`): step `Refuse two readers of one concept that disagree`. `tools/policy/agreement_py.py` and `tools/policy/agreement.mjs` print `AGREEMENT ok` at `ffe2a716c7`, at main `3938f8d7d1` and at this head. The run was dispatched against the pin commit, which lacked main's newer files while the job takes graders from the base; that mix is the likely cause, the job log being unreadable from here. This head carries main. Cheaper detector: the same two commands on the merged tree, seconds.
- `pr-contract / pr-contract` (same run): the body then named an older head; this body names the current one. Cheaper detector: `prepr.sh --body-check`.
- `tests / fast (3.14, 2/4)` (`tests/entities.py`): run `51138788411` job `157930854677` at `0b5224e682` failed `null control (laundering)` (`1 of 3254 ENTITY CHECKS FAILED`). Cause: this branch shrank the frozen `tests/features.py` from 106225 to 106221 lines while `tests/features_frozen_budgets.json` kept `lines: 106226`; the check appends a two-line plant (106223) and expects the re-recorded manifest to read as a `lines` raise, which the slack hid. Fixed at `5a1cfc728d` by re-recording `lines` down to 106221; `budget_raise_gate.file_raises` on the planted re-record now reports `lines: 106221 -> 106223`. Cheaper detector: comparing `wc -l tests/features.py` against the manifest `lines` after any edit to the frozen script.
- `tests / fast (3.14, 1/4)` (`tests/entities.py`): R3 `8b2ac2127f` failed `R10 N-log-flood barrier` (`price_model.py::_keep_plausible_rows`), `P2 owners: peak_tie_rule` (`tariff.py::_tie_blend`), and the cascading P2 null-control check. Both causes were fixed in R4 `eb0e37a0bf` and re-verified at `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa` (`ALL 33 P2 owners PASSED`, `ALL 3 R10/R11 PASSED`). Cheaper detector: running the AST-based P2 owner and R10/R11 barrier checks from `tests/entities.py` locally catches both without waiting on the full `fast 1/4` CI shard.
- `tests / fast (3.14, 3/4)` (`tests/features.py`): R3 `8b2ac2127f` failed `#216` recovery (`covers_now` against unfrozen clock) and `#2233` empty days (double-freeze bridged the second fetch). Both were fixed in R4 `eb0e37a0bf` and re-verified at `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa` (`#216` 3/3 passed, `#2233` 3/3 passed, `features_freeze.py --check` `HOLDS`). Cheaper detector: running the extracted `#216`/`#2233` checks and `features_freeze.py --check` locally catches both in seconds.
- `tests / replay`: R3 run `50911436136` failed `synthetic-dhw-only.json: cycle_cost` (`cpu_ratio 2.3292` confirm / `2.3666` initial vs `ref31` class budget `2.2742`, `ref_ms 30.71`/`31.21`). Comparator: PR #4817 run `51038984756` (without this PR) also ran on `ref31` (`ref_ms 31.00`) and measured `cpu_ratio 2.2607` (0.6% below `2.2742`). At `cf147ef9345a048ed7c14a679e4fbbcdfbe377fa`, `cProfile` over `tests/replay.py --one tests/replay/synthetic-dhw-only.json` attributes `0.0436 s` total (`0.14%` of `30.2312 s` in `_async_update_data`) to all new functions added by this PR, well below the `+3.0%` delta between `2.3292` and `2.2607`. No cheaper static detector exists for runner-class variance near the `ref31` ceiling (CI's replay lane already runs the 1x confirmation re-measure).
- `tests / nightly-status`: non-required check inherited red from `main` (`mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)` in the last verification dispatch); outside this PR's diff; no cheaper PR-local detector exists because it reads the scheduled nightly dispatch status.
- `tests / typing`: earlier PR #4809 commit `24dbb3def6` (run `50878425757`, job `157047928963`) failed `tests/typing_ruler.py --mypy` on `errors did not grow [recorded 0, measured 1 (+1)]` and `by_code[no-any-return] did not grow [recorded 0, measured 1 (+1)]`; fixed in R3 `8b2ac2127f` (where `tests / typing` passed green in run `50911436136`) and preserved in R5 `cf147ef934`. Cheaper detector: running `$HPO_TYPING_PYTHON tests/typing_ruler.py --mypy` locally (~14 s) catches mypy regressions before push.
- `gate`: red on R3 because `tests / mutation`, `tests / mutation-autofix`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 3/4)`, and `tests / replay` were red; each unit is answered above.

## Forward-carry

`none`

## Friction

`none`

## Unpinned sites

None. Every site this diff adds or edits, by content anchor against the merge base:

| site | state | killed by |
|---|---|---|
| `custom_components/heatpump_optimizer/coordinator.py:6775 GUARD_OFF` | pinned | `tests/features_cycle.py` |
| `custom_components/heatpump_optimizer/coordinator.py:9028 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:212 CMP_BOUND` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:212 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:221 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:221 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:222 CMP_BOUND` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:226 RETURN_DEL` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:238 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:241 RETURN_DEL` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:248 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:254 CMP_BOUND` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:255 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:255 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:255 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:256 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:256 RETURN_DEL` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:314 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:410 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/grid_fee.py:412 RETURN_DEL` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/price_model.py:62 CONST` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/price_model.py:800 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/price_model.py:803 CMP_BOUND` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/price_model.py:803 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/price_model.py:805 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/price_model.py:974 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:411 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:421 CMP_BOUND` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:774 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:775 RETURN_DEL` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:780 CMP_BOUND` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:780 RETURN_DEL` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:794 RETURN_DEL` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:923 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:928 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:929 CLAMP_DROP` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:929 RETURN_DEL` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:1025 CMP_BOUND` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:1025 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:1031 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:1048 CMP_BOUND` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:1048 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:1051 GUARD_OFF` | pinned | `tests/guard_pins.py` |
| `custom_components/heatpump_optimizer/tariff.py:1053 RETURN_DEL` | pinned | `tests/guard_pins.py` |

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
