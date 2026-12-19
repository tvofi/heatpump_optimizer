Fixer-led fix for `R11-D12-TWOZONE-LEARNER-P2` (resolving `R11-D12-no-indoor-lower-floor` carry item `9d280c72`, route `r11-d12-twozone-learner-p2-r2`).

### Architect note (product choice and mechanism)

On a two-zone install with an indoor sensor and no lower-floor temperature sensor, `R11-D12-TWOZONE-NO-LOWER-LEARNER` (#4252) added `carried_lower_zone` so the fabric replay carries the modelled lower floor between cycles. Two remaining gaps left `house_heat_loss_scale` drifting below `1.0` at startup and with an unsensed slab:

1. **Setup's first carried interval (`LOWER_ZONE_CARRIED`, `opening_lower_interval`, `ThermalModel.lower_zone_at_rest`)**: Nothing persists the carried lower zone across a restart or setup, so `_close_fabric_interval()` opened the first carried interval on `room_temperature` (the upper-floor stand-in, ~0.8–1.0 K colder than the true lower floor). The carry replay then took the lower zone's time constant to recover, and `house_heat_loss_scale` booked the gap as loss (`0.8904` after 24 cycles / 12 h at `1.43` kW; `0.7606` with `--restart-every 24` over 96 cycles).
2. **Unsensed slab propagation (`slab_prior`, `_propagated_slab(..., interval)`)**: `_propagated_slab` replayed `prior` from `ctx._current_state`, whose `lower_floor_temperature` was still the room stand-in rather than the learners' opening lower zone, cooling the estimated slab by ~1 K (`26.397` vs true `27.347` °C) and dragging `house_heat_loss_scale` to `0.9005` over 192 cycles.

**Alternatives considered**: freezing the house learner on every two-zone install without a lower-floor sensor was rejected because it permanently disables house heat-loss adaptation (`--truth-scale 1.2` / `0.8` perturbations stay stuck at `1.0000`), whereas opening the first carried interval at `ThermalModel.lower_zone_at_rest` and propagating the unsensed slab from `interval.state.lower_floor_temperature` preserves learning on every mapped sensor combination (`house_scale=1.1882` at `truth_scale=1.2`, `0.8117` at `0.8`) while leaving every other D12 combination unchanged.

To avoid growing `coord_footprint` (`tools/audit/archscore/vector.py`), `LOWER_ZONE_CARRIED` (keyed by `WeakSet` on `ThermalModel`), `opening_lower_interval`, `slab_prior`, and the updated `carried_lower_zone` live in `fabric_learning.py` (no `coord` parameter, under `MODULE_LOC_LIMIT`), keeping `Architecture score: dS +0.0000 NULL` (`coord_footprint` unchanged at `2486`).

## Head

`6148417b7f10cf0a135c0a2b2292d9001629f795` (merge base `origin/main` `94b29e25578a916950e934e108498efac0b157bb`, verified `2026-12-14T02:15:29Z`)

## Mutation proof

```text
PROOF custom_components/heatpump_optimizer/coordinator.py:1122 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:1147 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5782 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/fabric_learning.py:132 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

Earlier run on pre-pin-drop commit `91c2fdd6431b5ef237c768aba03e7f7d49343d80` (identical production tree) also killed:
- `fabric_learning.py:142 GUARD_OFF`, `fabric_learning.py:156 GUARD_OFF`, `fabric_learning.py:157 CALL_DEL`, `thermal_model.py:4157 CONST_SWAP` (`tests/features_model.py` exited non-zero on each).

## Unpinned sites

8 added sites in `custom_components/`, all in the `tests/features_model.py` closure (to be pinned by `mutation-autofix`):
- `custom_components/heatpump_optimizer/coordinator.py:5782 RETURN_DEL`
- `custom_components/heatpump_optimizer/fabric_learning.py:132 GUARD_OFF`
- `custom_components/heatpump_optimizer/fabric_learning.py:137 RETURN_DEL`
- `custom_components/heatpump_optimizer/fabric_learning.py:142 GUARD_OFF`
- `custom_components/heatpump_optimizer/fabric_learning.py:144 RETURN_DEL`
- `custom_components/heatpump_optimizer/fabric_learning.py:156 BOOLOP`
- `custom_components/heatpump_optimizer/fabric_learning.py:156 GUARD_OFF`
- `custom_components/heatpump_optimizer/thermal_model.py:4159 RETURN_DEL`

## Null control

At merge base `94b29e25578a916950e934e108498efac0b157bb`:
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 24 | grep CELL` (`sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349`): `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=0.8904`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 96 | grep CELL`: `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=0.9815`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.29 --cycles 96 | grep CELL`: `indoor` `house_scale=1.0000`, `indoor_no_lower` `house_scale=0.9937`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.15 --cycles 96 | grep CELL`: `indoor` `house_scale=0.9998`, `indoor_no_lower` `house_scale=1.0099`.
- `dev/audit/harnesses/twozone_lower_carry.py` (`sha1 42eb8b5c03166d03c78ba91ff947757badbeb2bf`) on `94b29e25578a`: `--cycles 192 --no-oracle-slab --power-entity` gives `no_lower` `house_scale=0.9005 slab=26.397 (true_slab=27.347)` vs `lower` `house_scale=1.0000`; `--cycles 24` gives `no_lower` `house_scale=0.8904`; `--restart-every 24 --cycles 96` gives `no_lower` `house_scale=0.7606`.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` and `PYTHONPATH=tests/hastub python3 tests/env_drift.py`: `NO UNCLAIMED DRIFT` across all 56 golden and 5 env-drift scenarios (`coord_two_zone` and all other non-may-drift goldens byte-identical to `origin/main`).

## Raise justification

Payments tried: moved `LOWER_ZONE_CARRIED`, `opening_lower_interval`, and `slab_prior` out of `coordinator.py` into `fabric_learning.py` (taking no `coord`, paying `coord_footprint +4` back to `2486` and cutting the raise from `+22/+23/+1` to `+12/+12/+1`); kept `lower_zone_at_rest` (8 LOC) on `ThermalModel` because `ThermalModel` owns `_two_zone_rates` and `_zone_loss` (moving it into `fabric_learning.py` would either cross `private_cross_module` or duplicate `_two_zone_rates`); kept minimal wiring in `_closed_carrying_lower_zone` (+3 LOC) and `_propagated_slab` (+0 LOC), where `+1 seam_cut_total` (`415 -> 416`) comes from `StateFlow` tracing `interval` through `_propagated_slab`'s `float(...)` return across `_async_learn_interval -> _update_current_state`; refused deleting docstrings or working functionality merely to fit. Raise recorded under mandate `#6893738184`.
Architecture score: dS +0.0000 NULL

## Figures

- `python3 tools/audit/archscore/score.py --diff 94b29e25578a HEAD`: `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16767 <= 16767`, `module_excess_loc=21604 <= 21604`, `seam_cut_total=416 <= 416`, `coordinator_private_reach=0 <= 0`)
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`0 errors across 0 codes`)
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 192 FEATURE CHECKS (MODEL SEAM) PASSED` (covers D12 carry/setup/slab-prior matrices, `lower_zone_at_rest` within `1e-6 K`, 1st-to-2nd close state transition, and 12 h / 96 h closed loops)
- `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6489 FEATURE CHECKS PASSED` (run on pre-merge `91c2fdd643`)
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` & `tests/arch_score_head.py`: passed
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 24 | grep CELL` (`sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349`): `indoor` `house_scale=1.0000 ratio=1.0000`; `indoor_no_lower` `house_scale=1.0000` (vs `0.8904` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 96 | grep CELL`: `indoor` `house_scale=1.0000 ratio=0.9999`; `indoor_no_lower` `house_scale=1.0000` (vs `0.9815` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 192 --no-oracle-slab --power-entity` (`sha1 42eb8b5c03166d03c78ba91ff947757badbeb2bf`): `no_lower` `house_scale=1.0002 slab=27.414 true_slab=27.347 baseline_lower=24.585 true_lower=24.532 min_scale=0.7910` (vs `0.9005` / `26.397` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 24`: `no_lower` `house_scale=1.0000 baseline_lower=24.532 true_lower=24.532` (vs `0.8904` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --restart-every 24 --cycles 96`: `no_lower` `house_scale=1.0000 baseline_lower=24.532` (vs `0.7606` on base)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --truth-scale 1.2 --cycles 96` & `--truth-scale 0.8 --cycles 96` (on `f92e5c6df2` / pre-merge `cdf988ff11`): `no_lower` `house_scale=1.1882` (null `lower` `1.1706`) and `0.8117` (null `lower` `0.8294`)

## Red checks

`budget-raise-gate`: this diff raises `tests/structure_budgets.json` (`class_excess_loc: 16755 -> 16767`, `module_excess_loc: 21592 -> 21604`, `seam_cut_total: 415 -> 416`), so the gate is red until tvofi (or an approving review under mandate `#6893738184`) approves at the head. No cheaper detector separates it: the raise is the change, and only an approving review turns it.
- `tests / mutation` at 6148417b7f10: red by construction on the 8 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- Slab first-seed transient (`slab_keep.async_first_seed`, #4239 seam, `min_scale=0.7910` in `twozone_lower_carry.py --no-oracle-slab --power-entity`, class `#3760`, outside this group's seam): Carry: #3760
- `R11-D12-TWOZONE-NO-LOWER-LEARNER` carry 1 (`#3760`, class `N-confounded-learner`: the round-11 class enumerator and unobserved-DHW probe named in `dev/audit/rounds/round11/sweep-N-confounded-learner.md` are not present on `origin/main` at `94b29e25578a`; residual instances outside this group's seam and class RCA/barrier): Carry: #3760

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
