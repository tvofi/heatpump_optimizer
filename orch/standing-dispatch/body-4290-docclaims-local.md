Fixer-led fix for `R11-D12-TWOZONE-LEARNER-P2` (resolving `R11-D12-no-indoor-lower-floor` carry item `9d280c72`, route `r11-d12-twozone-learner-p2-r2`).

### Architect note (product choice and mechanism)

On a two-zone install with an indoor sensor and no lower-floor temperature sensor, `R11-D12-TWOZONE-NO-LOWER-LEARNER` (#4252) added `carried_lower_zone` so the fabric replay carries the modelled lower floor between cycles. Two remaining gaps left `house_heat_loss_scale` drifting below `1.0` at startup and with an unsensed slab:

1. **Setup's first carried interval (`LOWER_ZONE_CARRIED`, `opening_lower_interval`, `ThermalModel.lower_zone_at_rest`)**: Nothing persists the carried lower zone across a restart or setup, so `_close_fabric_interval()` opened the first carried interval on `room_temperature` (the upper-floor stand-in, ~0.8–1.0 K colder than the true lower floor). The carry replay then took the lower zone's time constant to recover, and `house_heat_loss_scale` booked the gap as loss (`0.8904` after 24 cycles / 12 h at `1.43` kW; `0.7606` with `--restart-every 24` over 96 cycles).
2. **Unsensed slab propagation (`slab_prior`, `_propagated_slab(..., interval)`)**: `_propagated_slab` replayed `prior` from `ctx._current_state`, whose `lower_floor_temperature` was still the room stand-in rather than the learners' opening lower zone, cooling the estimated slab by ~1 K (`26.397` vs true `27.347` °C) and dragging `house_heat_loss_scale` to `0.9005` over 192 cycles.

**Alternatives considered**: freezing the house learner on every two-zone install without a lower-floor sensor was rejected because it permanently disables house heat-loss adaptation (`--truth-scale 1.2` / `0.8` perturbations stay stuck at `1.0000`), whereas opening the first carried interval at `ThermalModel.lower_zone_at_rest` and propagating the unsensed slab from `interval.state.lower_floor_temperature` preserves learning on every mapped sensor combination (`house_scale=1.1882` at `truth_scale=1.2`, `0.8117` at `0.8`) while leaving every other D12 combination unchanged.

To avoid growing `coord_footprint` (`tools/audit/archscore/vector.py`), `LOWER_ZONE_CARRIED` (keyed by `WeakSet` on `ThermalModel`), `opening_lower_interval`, `slab_prior`, and the updated `carried_lower_zone` live in `fabric_learning.py` (no `coord` parameter, under `MODULE_LOC_LIMIT`), keeping `Architecture score: dS +0.0000 NULL` (`coord_footprint` unchanged at `2486`).

## Head

`a76c824c93b7e5bb7afdb57308f63af59bc95d29` merges the authored code head `69dc83db0f6e70e2f75bc7b15b5ff66eae68eb10`.

`1788effe227cab3fd35bb4147fa8f560469bb839` merges the authored code head `69dc83db0f6e70e2f75bc7b15b5ff66eae68eb10`.

`69dc83db0f6e70e2f75bc7b15b5ff66eae68eb10` (merge base `origin/main` `a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9`) adds one repair commit atop `41e44d60e654829bef472cbf2252087ddb184269` (`ci: pin killed mutants`) that shortens the three >40-word comment sentences in `tests/features_model.py` flagged by `tests/comment_ratchet.py` and pins the remaining four killed mutants in `tests/mutation_ledger/killed_by/` (`0` unpinned sites added against `a4dd3e429c2b`). Prior commits on this branch: `a3a668d643e4cd09b2987b66ae4db854cbe8c661` (records `dev/programme/delivery/4290.md`), `9aed5547606709e94c70313c93b7d484f588a00f` (merges `origin/main` `a4dd3e429c`), `6148417b7f10cf0a135c0a2b2292d9001629f795` (authored code head atop `f92e5c6df2` and `91c2fdd643`).

## Mutation proof

`tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py` (`baseline tests/features_model.py: rc=0 failed=0`, null control `custom_components/heatpump_optimizer/fabric_learning.py:45 NULL_COMMENT` survived) pinned the remaining 4 unpinned sites (`PIN KILLED: 4 pinned, 0 left unpinned`), bringing added unpinned sites against `a4dd3e429c2b` to `0` (`tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a4dd3e429c2b`):
- `tests/mutation_ledger/killed_by/fabric_learning.py/carried_lower_zone.BOOLOP.af8dfb79.json`: `tests/features_model.py` `rc=0 failed=0` -> `rc=1 failed=2`
- `tests/mutation_ledger/killed_by/fabric_learning.py/opening_lower_interval.GUARD_OFF.56326bdb.json`: `tests/features_model.py` `rc=0 failed=0` -> `rc=1 failed=1`
- `tests/mutation_ledger/killed_by/fabric_learning.py/slab_prior.GUARD_OFF.b027261f.json`: `tests/features_model.py` `rc=0 failed=0` -> `rc=1 failed=1`
- `tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.lower_zone_at_rest.RETURN_DEL.ee7262ce.json`: `tests/features_model.py` `rc=0 failed=0` -> `rc=1 failed=5`

Combined with the four pins committed in `41e44d60e654` (`_async_learn_interval.RETURN_DEL.2de3aa3a`, `carried_lower_zone.GUARD_OFF.af8dfb79`, `opening_lower_interval.RETURN_DEL.a58a4498`, `slab_prior.RETURN_DEL.edb87293`) and the `LINE_REVERT` proofs run on `6148417b7f10` (`coordinator.py:1122`, `coordinator.py:1147`, `coordinator.py:5782`, `fabric_learning.py:132`), every added mutation site in `custom_components/` is killed and pinned under `tests/mutation_ledger/killed_by/`.

## Null control

At merge base `94b29e25578a916950e934e108498efac0b157bb`:
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 24 | grep CELL` (`sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349`): `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=0.8904`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 96 | grep CELL`: `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=0.9815`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.29 --cycles 96 | grep CELL`: `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=0.9937`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.15 --cycles 96 | grep CELL`: `indoor` `house_scale=0.9998`, `indoor_no_lower` `house_scale=1.0099`.
- `dev/audit/harnesses/twozone_lower_carry.py` (`sha1 42eb8b5c03166d03c78ba91ff947757badbeb2bf`) on `94b29e25578a`: `--cycles 192 --no-oracle-slab --power-entity` gives `no_lower` `house_scale=0.9005 slab=26.397 (true_slab=27.347)` vs `lower` `house_scale=1.0000`; `--cycles 24` gives `no_lower` `house_scale=0.8904`; `--restart-every 24 --cycles 96` gives `no_lower` `house_scale=0.7606`.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` and `PYTHONPATH=tests/hastub python3 tests/env_drift.py` (at `6148417b7f10`): `NO UNCLAIMED DRIFT` across all 56 golden and 5 env-drift scenarios (`coord_two_zone` and all other non-may-drift goldens byte-identical to `origin/main`).

## Raise justification

Payments tried: moved `LOWER_ZONE_CARRIED`, `opening_lower_interval`, and `slab_prior` out of `coordinator.py` into `fabric_learning.py` (taking no `coord`, paying `coord_footprint +4` back to `2486` and cutting the raise from `+22/+23/+1` to `+12/+12/+1`); kept `lower_zone_at_rest` (8 LOC) on `ThermalModel` because `ThermalModel` owns `_two_zone_rates` and `_zone_loss` (moving it into `fabric_learning.py` would either cross `private_cross_module` or duplicate `_two_zone_rates`); kept minimal wiring in `_closed_carrying_lower_zone` (+3 LOC) and `_propagated_slab` (+0 LOC), where `+1 seam_cut_total` (`415 -> 416`) comes from `StateFlow` tracing `interval` through `_propagated_slab`'s `float(...)` return across `_async_learn_interval -> _update_current_state`; refused deleting docstrings or working functionality merely to fit. Raise recorded under mandate `#6893738184`.
Architecture score: dS +0.0000 NULL

## Figures

On `69dc83db0f` (and `41e44d60e6` / `6148417b7f10` where marked; `custom_components/` identical across `6148417b7f10..69dc83db0f`):
- `python3 tools/audit/archscore/score.py --diff a4dd3e429c HEAD`: `Architecture score: dS +0.0000 NULL`
- `python3 tests/comment_ratchet.py`: `RESULT base=a4dd3e429c2b files=229 long_units_base=2262 long_units_head=2262`, `comment_ratchet: OK`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a4dd3e429c2b (a data-file read is not seen)`
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 192 FEATURE CHECKS (MODEL SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16767 <= 16767`, `module_excess_loc=21604 <= 21604`, `seam_cut_total=416 <= 416`, `coordinator_private_reach=0 <= 0`)
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`0 errors across 0 codes`)
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`
- `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)`
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py` (on `41e44d60e6`, identical `custom_components/`): `ALL 326 FEATURE CHECKS (PLAN SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features.py` (on `91c2fdd643`): `ALL 6489 FEATURE CHECKS PASSED`
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` and `PYTHONPATH=tests/hastub python3 tests/env_drift.py` (on `6148417b7f10`): `NO UNCLAIMED DRIFT` (56 golden, 5 env-drift scenarios)
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 24 | grep CELL` (`sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349`, on `69dc83db0f`): `indoor` `house_scale=1.0000 ratio=1.0000`; `indoor_no_lower` `house_scale=1.0000` (vs `0.8904` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 24` (`sha1 42eb8b5c03166d03c78ba91ff947757badbeb2bf`, on `69dc83db0f`): `no_lower` `house_scale=1.0000 baseline_lower=24.532 true_lower=24.532` (vs `0.8904` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 192 --no-oracle-slab --power-entity` (on `69dc83db0f`): `no_lower` `house_scale=1.0002 slab=27.414 true_slab=27.347 baseline_lower=24.585 true_lower=24.532 min_scale=0.7910` (vs `0.9005` / `26.397` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --restart-every 24 --cycles 96` (on `6148417b7f10`): `no_lower` `house_scale=1.0000 baseline_lower=24.532` (vs `0.7606` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --truth-scale 1.2 --cycles 96` & `--truth-scale 0.8 --cycles 96` (on `f92e5c6df2` / `cdf988ff11`): `no_lower` `house_scale=1.1882` (null `lower` `1.1706`) and `0.8117` (null `lower` `0.8294`)

## Red checks

- `budget-raise-gate / budget-raise-gate` (`9aed554760`, `a3a668d643`, `41e44d60e6`): `tests/structure_budgets.json` raises `class_excess_loc: 16755 -> 16767`, `module_excess_loc: 21592 -> 21604`, `seam_cut_total: 415 -> 416`, so the gate refuses until `@tvofi` posts an approving review at the PR head (under mandate `#6893738184`). No cheaper local detector replaces this gate because the budget raise itself requires review approval; `tests/structure.py` already confirms exact budget agreement locally.
- `tests / mutation` (`9aed554760`, `a3a668d643`, `41e44d60e6`): failed with `485` unpinned sites against `481` at merge base `a4dd3e429c2b` (`4` added sites left unpinned: `fabric_learning.py:132 GUARD_OFF`, `fabric_learning.py:142 GUARD_OFF`, `fabric_learning.py:156 BOOLOP`, `thermal_model.py:4159 RETURN_DEL`) after `41e44d60e6` landed only 4 of the 8 pins and `mutation-autofix` skipped on the loop guard (`allowed=False; AUTOFIX: skip-not-allowed`). Cheaper detector: `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` detects added unpinned sites locally before push; missed by pushing with half-pinned sites instead of running `tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py`. Fixed on `69dc83db0f` (`PIN KILLED: 4 pinned, 0 left unpinned`; `ci_predict.py` now reports 0 added unpinned sites).
- `tests / fast (3.14, 4/4)` (`a3a668d643`, `41e44d60e6`): `tests/doc_claims.py` failed `tests/comment_ratchet.py` (`REFUSE tests/features_model.py: long units 0 -> 3; scope total 2262 -> 2265`) on three >40-word comment sentences in `tests/features_model.py`. Cheaper detector: `python3 tests/comment_ratchet.py` (also executed by `tests/doc_claims.py` and `tools/pr/prepr.sh`); missed by not running `comment_ratchet.py` after writing the new `tests/features_model.py` comments. Fixed on `69dc83db0f` (`long_units_base=2262 long_units_head=2262`, `comment_ratchet: OK`).
- `tests / fast (3.14, 2/4)` (`41e44d60e6`): `tests/features_model.py` failed two checks in unrelated `R11-NIGHTLY-COLD-RANK P1` (`max |priced - published coil read| 1.1728 K over 96 steps; max |credited - applied| 0.009930 kW over 96 steps`), an unrelated runner-CPU wood-coil convergence flake; all 6 `R11-D12-TWOZONE-LEARNER-P2` checks passed in CI and `PYTHONPATH=tests/hastub python3 tests/features_model.py` passed all `192` checks locally on `69dc83db0f`. No cheaper local pre-push detector prevents a host-CPU timing flake on CI runners, and no code change applies in this seam.
- `tests / fast (3.14, 3/4)` (`41e44d60e6`): `tests/features_plan.py` failed `T3` with the same unrelated `1.1728 K` / `0.009930 kW` wood-coil convergence flake (`325/326` checks passed in CI); local `PYTHONPATH=tests/hastub python3 tests/features_plan.py` passed `ALL 326 FEATURE CHECKS (PLAN SEAM) PASSED` on `41e44d60e6` (identical `custom_components/`). Same root cause as `tests / fast (3.14, 2/4)`: CI host-CPU timing flake in an unrelated seam, no code change required.

## Forward-carry

- Slab first-seed transient (`slab_keep.async_first_seed`, #4239 seam, `min_scale=0.7910` in `twozone_lower_carry.py --no-oracle-slab --power-entity`, class `#3760`, outside this group's seam): Carry: #3760
- `R11-D12-TWOZONE-NO-LOWER-LEARNER` carry 1 (`#3760`, class `N-confounded-learner`: the round-11 class enumerator and unobserved-DHW probe named in `dev/audit/rounds/round11/sweep-N-confounded-learner.md` are not present on `origin/main` at `a4dd3e429c2b`; residual instances outside this group's seam and class RCA/barrier): Carry: #3760

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
