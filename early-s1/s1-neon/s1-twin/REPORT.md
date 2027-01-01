# Audit Round 13 — D3-s1-twin Report

- **Dimension**: D3 (Test-suite gaps & resource use)
- **Scope**: `D3-s1` (12 files: `batchmath.py`, `coordinator.py`, `defrost.py`, `dhw_planner.py`, `flow_lift.py`, `grid_fee.py`, `optimizer.py`, `price_model.py`, `process_worker.py`, `sysid.py`, `tariff.py`, `thermal_model.py`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Exposure**: none (no earlier findings, issues, PRs, or paired-finder directory read; only the prompt's known-open list and carry IDs C1..C28)
- **Timing caveat**: All wall/CPU times are **provisional (`provisional: true`)**; runs occurred on a shared 4-vCPU container (`load1` 1.86–9.43, sibling seat present).

## Method & Harnesses

- `dev/audit/rounds/round13/D3/s1-twin/d3_m1_census.py` — D3.M1 mutation inventory census over `tests/mutation_table.py:inventory` filtered to the 12 `D3-s1` files, separating `killed`, `triaged`, `debt:D3-s1`, `unrecorded`, and non-behavioral `killed_by` pins (`tests/typing_ruler.py`, `tests/structure.py`, `tests/harness_headers.py`).
- `dev/audit/rounds/round13/D3/s1-twin/d3_prescreen.py` — D3.M2/M5 single-line mutation driver using isolated `custom_components/` copies, `mutation_table.py`'s `failing_count` rules, staleness/inherited-claims filtering, optional `--null-control`, and optional `--drift-base` running `tests/env_drift.py --all 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` with SHA-256 restore verification.
- `dev/audit/rounds/round13/D3/s1-twin/d3_s1_witness.py` — Standalone behavioral contract witnesses hooking `_memoized_value_and_gradient`, `_one_state_ua_halfwidth`, `_ridged`, and `_bucket_index` under baseline vs `--perturb` single-line mutations.
- `dev/audit/rounds/round13/D3/s1-twin/d3_m5_resources.py` — D3.M5 static/recorded resource-use analysis over `tests/closures.json` and `tests/closures_recorded/` for the 40 scripts touching `D3-s1` files.

## Findings (D3-s1-71 .. D3-s1-75)

| ID | Step | Severity | Site | Witness (base -> perturb) | Closure scripts survived |
|---|---|---|---|---|---|
| `D3-s1-71` | D3.M2 | high | `optimizer.py:1459` `GUARD_OFF` | `excess_over_cap`: `0` -> `88` (`len`: `512` -> `600`) | `guard_pins.py`, 10 fast scripts, `env_drift.py --all` (57/57, 440.42s*); `structure.py` failed only `dead_top_level_symbols 1 > 0 (+1)` |
| `D3-s1-72` | D3.M2 | medium | `sysid.py:1125` `GUARD_OFF` | `zero_div_at_beta2_0`: `0` -> `1`; `finite_garbage_at_beta2_1e_13`: `0` -> `1` | `guard_pins.py`, 10 fast scripts, `env_drift.py --all` (57/57, 373.17s*) |
| `D3-s1-73` | D3.M2 | medium | `sysid.py:1137` `GUARD_OFF` | `returned_nan`: `0` -> `1` (`returned_inf`: `1` -> `0`) | `guard_pins.py`, 10 fast scripts, `env_drift.py --all` (57/57, 467.99s*) |
| `D3-s1-74` | D3.M2 | medium | `sysid.py:1061` `GUARD_OFF` | `nonfinite_elements`: `0` -> `1` (`sentinel_elements`: `4` -> `0`) | `guard_pins.py`, 10 fast scripts, `env_drift.py --all` (57/57, 324.40s*) |
| `D3-s1-75` | D3.M1 | high | `D3-s1` `killed_by` pins | `non_behavioral_killed_by`: `130` -> `103` (drop `sysid.py`) | 14/19 sampled survived `guard_pins.py`; 5/19 killed by `guard_pins.py` (mis-attributed) |

*`*` = provisional wall time (`provisional: true`). Full `GATE_SCOPE=full GOLDEN_MODE=drift` confirmation (including `tests/stress.py`, `edge.py`, `backtest.py`, `features.py`, `entities.py`, and remaining `features_*.py` scripts) is owed to the quiet window.*

## D3.M1 Summary

- Total inventory: `13417` sites; `D3-s1` (12 files): `3270` sites (`killed=3053`, `triaged=184`, `debt:D3-s1=33`, `unrecorded=0`).
- Non-behavioral `killed_by` pins in `D3-s1`: `130` total (`tests/typing_ruler.py`=102, `tests/structure.py`=22, `tests/harness_headers.py`=6).
- All 184 `triaged` sites in `D3-s1` carry verdict `equivalent`; 17 anchors (37 sites) map multiple rewrites onto one anchor key (e.g., `thermal_model.py:2327`).

## D3.M2 Pre-screen Table (52 Executed Sites)

All 33 `debt:D3-s1` sites + 19 high-consequence non-behavioral `killed_by` sites were run against `tests/guard_pins.py` (plus 10 fast scripts and `env_drift.py --all` on top candidates). Note: `tests/deployment_shape.py` initially threw `CalledProcessError` (`git ls-files` rc=128) in the `.git`-less baseline export during the `DEBT-23`/`DEBT-28` batch; it was re-run cleanly from the git worktree (`rc=0`, `fc=0`) for both.

- **Killed by `tests/guard_pins.py` (11)**: `DEBT-20`, `DEBT-21`, `DEBT-22`, `DEBT-25`, `DEBT-29`, `DEBT-32` (stale `debt:D3-s1` marks) and `NB-090`, `NB-102`, `NB-103`, `NB-104`, `NB-106` (mis-attributed non-behavioral pins).
- **Survived `tests/guard_pins.py` (41)**: listed with D3.M4 answers below.
- **Drift timed out / re-run**: `DEBT-27` first `env_drift.py --all` attempt timed out at `480.13s` (`rc=-9`); re-run cleanly finished in `373.17s` (`rc=0`, `fc=0`, 57/57 fixtures clean).
- **Null control**: `coordinator.py:439` comment-only edit survived `debug_collect.py` and `deployment_shape.py` (`killed=0`).
- **Known open `D3-s1-01`**: `coordinator.py:4615 BOOLOP` (`and` -> `or`) changes `_fetch_weather_forecast` from `(True, True, 2.0)` to `(False, True, -8.0)`; `tests/features.py:42198-42212` (`_wx_kept`) already pins keeping the previous 24-entry `2.0` forecast marked stale.

## D3.M3 Top Six Candidates (Quiet-Window Gate Owed)

1. `NB-073` — `optimizer.py:1459 GUARD_OFF` (`D3-s1-71`)
2. `DEBT-27` — `sysid.py:1125 GUARD_OFF` (`D3-s1-72`)
3. `DEBT-28` — `sysid.py:1137 GUARD_OFF` (`D3-s1-73`)
4. `DEBT-23` — `sysid.py:1061 GUARD_OFF` (`D3-s1-74`)
5. `DEBT-24` — `sysid.py:1097 CMP_BOUND` (`_slab_ua_profile_halfwidth` boundary `<=` -> `<`)
6. `DEBT-26` — `sysid.py:1125 CMP_BOUND` (`beta2 <= 1e-12` -> `<`)

## D3.M4 Verifier's Question (41 `guard_pins.py` Survivors)

| ID | File:Line | Kind | Old | What check should have failed |
|---|---|---|---|---|
| `DEBT-01` | `coordinator.py:439` | `CMP_BOUND` | `return value if value is None or lo <= value <= hi else None` | `_within_window` accepts exact lower bound `lo` |
| `DEBT-02` | `coordinator.py:439` | `CMP_BOUND` | `return value if value is None or lo <= value <= hi else None` | `_within_window` accepts exact upper bound `hi` |
| `DEBT-03` | `coordinator.py:4722` | `CMP_BOUND` | `if t < now or t > horizon:` | `get_solar_forecast` includes point at exact `t == now` |
| `DEBT-04` | `coordinator.py:4722` | `CMP_BOUND` | `if t < now or t > horizon:` | `get_solar_forecast` includes point at exact `t == horizon` |
| `DEBT-05` | `optimizer.py:564` | `CONST` | `_RESOLVED_CANDIDATES = 2` | `_resolved_runs` candidate count stays pinned (cost/time trade-off) |
| `DEBT-06` | `optimizer.py:577` | `GUARD_OFF` | `if opt.config.clamp_planned_levels:` | `_resolved_runs` respects `clamp_planned_levels` |
| `DEBT-07` | `optimizer.py:598` | `CMP_BOUND` | `heats = (hi >= floor) & ((other <= 0.0) \| (space >= floor / 2.0))` | `_run_candidates` `hi >= floor` boundary test |
| `DEBT-08` | `optimizer.py:598` | `CMP_BOUND` | `heats = (hi >= floor) & ((other <= 0.0) \| (space >= floor / 2.0))` | `_run_candidates` `other <= 0.0` boundary test |
| `DEBT-09` | `optimizer.py:598` | `CMP_BOUND` | `heats = (hi >= floor) & ((other <= 0.0) \| (space >= floor / 2.0))` | `_run_candidates` `space >= floor / 2.0` boundary test |
| `DEBT-10` | `optimizer.py:622` | `CMP_BOUND` | `on, off = plan >= floor - 1e-9, plan <= 0.0` | `_run_bounds` `plan >= floor - 1e-9` boundary test |
| `DEBT-11` | `optimizer.py:622` | `CMP_BOUND` | `on, off = plan >= floor - 1e-9, plan <= 0.0` | `_run_bounds` `plan <= 0.0` boundary test |
| `DEBT-12` | `optimizer.py:675` | `CLAMP_DROP` | `hi = np.minimum(hi, np.maximum(p_max - other, 0.0))` | `_stage_box` caps `hi` at `p_max - other` |
| `DEBT-13` | `optimizer.py:675` | `CLAMP_DROP` | `hi = np.minimum(hi, np.maximum(p_max - other, 0.0))` | `_stage_box` floors `p_max - other` at `0.0` |
| `DEBT-14` | `optimizer.py:676` | `CLAMP_DROP` | `lo = np.minimum(lo, hi)` | `_stage_box` keeps `lo <= hi` |
| `DEBT-15` | `optimizer.py:677` | `CMP_BOUND` | `cycled = (not opt.config.clamp_planned_levels) & (other <= 0.0) & (hi < ` | `_stage_box` `hi < floor` boundary test |
| `DEBT-16` | `optimizer.py:677` | `CMP_BOUND` | `cycled = (not opt.config.clamp_planned_levels) & (other <= 0.0) & (hi < ` | `_stage_box` `other <= 0.0` boundary test |
| `DEBT-17` | `optimizer.py:1459` | `CMP_BOUND` | `if len(memo) > _EVAL_MEMO_MAX_ENTRIES:` | `_memoized_value_and_gradient` exact cap boundary (`len == 512`) |
| `DEBT-18` | `sysid.py:85` | `CONST` | `TWO_ZONE_SIZING_HEADROOM_C = 0.05` | `TWO_ZONE_SIZING_HEADROOM_C` sized-step margin test |
| `DEBT-19` | `sysid.py:395` | `CLAMP_DROP` | `dt = min(dt_hours, remaining)` | `_predict_step_excursion_plant` non-multiple phase length test |
| `DEBT-23` | `sysid.py:1061` | `GUARD_OFF` | `if not bool(np.all(np.isfinite(e))):` | `_ridged` non-finite error returns `1e12` sentinel vector (`D3-s1-74`) |
| `DEBT-24` | `sysid.py:1097` | `CMP_BOUND` | `if _profiled_cost(x_hat[0] + sign * UA_ADOPTION_HALFWIDTH_BAR) <= thresh` | `_slab_ua_profile_halfwidth` exact `cost == threshold` returns `inf` |
| `DEBT-26` | `sysid.py:1125` | `CMP_BOUND` | `if beta2 <= 1e-12:` | `_one_state_ua_halfwidth` exact `beta2 == 1e-12` returns `inf` |
| `DEBT-27` | `sysid.py:1125` | `GUARD_OFF` | `if beta2 <= 1e-12:` | `_one_state_ua_halfwidth` `beta2 == 0.0` / `1e-13` returns `inf` (`D3-s1-72`) |
| `DEBT-28` | `sysid.py:1137` | `GUARD_OFF` | `if not np.isfinite(var_ua) or var_ua < 0.0:` | `_one_state_ua_halfwidth` negative/NaN `var_ua` returns `inf` (`D3-s1-73`) |
| `DEBT-30` | `sysid.py:1287` | `CLAMP_DROP` | `x0 = np.array([np.log(max(ua0, 1e-3)), np.log(max(cr0, 1e-2)), g])` | `_declared_night_halfwidth` `ua0 < 1e-3` seed floor |
| `DEBT-31` | `sysid.py:1287` | `CLAMP_DROP` | `x0 = np.array([np.log(max(ua0, 1e-3)), np.log(max(cr0, 1e-2)), g])` | `_declared_night_halfwidth` `cr0 < 1e-2` seed floor |
| `DEBT-33` | `thermal_model.py:1821` | `CMP_BOUND` | `return (inlet if gate is None or inlet > gate else gate) + float(lift_k)` | Equivalent (`inlet > gate` vs `>=` gives identical value at equality) |
| `NB-001` | `batchmath.py:47` | `GUARD_OFF` | `if n > PAIRWISE_BLOCK:` | `batchmath.row_sums` pairwise block branch (FP summation/perf check) |
| `NB-006` | `coordinator.py:1171` | `RETURN_DEL` | `return True` | `_async_undo_factory_reset` returns `True` on success |
| `NB-011` | `coordinator.py:1796` | `RETURN_DEL` | `return round(float(min(plan.dhw_temp_trajectory)), 2)` | `_sim_dhw_low` returns rounded min DHW temp (not `None`) |
| `NB-014` | `coordinator.py:2377` | `GUARD_OFF` | `if _refit_disagrees(advice, scale):` | `envelope_score` refit disagreement (`tests/features.py:23182` likely kills; mis-attributed to `structure.py`) |
| `NB-020` | `coordinator.py:3567` | `GUARD_OFF` | `if self._measured_power is None or (self._immersion_active and not eleme` | `_measured_power` / immersion guard (`tests/features_model.py` likely kills; mis-attributed to `typing_ruler.py`) |
| `NB-021` | `coordinator.py:3582` | `GUARD_OFF` | `if drawn is None or abs(drawn[0] - commanded_total) / max(commanded_tota` | `COP_TRACKING_ERROR_GATE` (`tests/features_model.py:10526` likely kills; mis-attributed to `typing_ruler.py`) |
| `NB-035` | `coordinator.py:5320` | `RETURN_DEL` | `return bool(reading is not None and reading.entity_id and reading.ok)` | `_reading_ok` returns `bool` (not `None`; mis-attributed to `structure.py`) |
| `NB-053` | `defrost.py:157` | `RETURN_DEL` | `return len(edges) - 2 if value >= edges[-1] else 0` | `defrost._bucket_index` returns clamp index for OOB temp (not `None`) |
| `NB-060` | `grid_fee.py:110` | `RETURN_DEL` | `return _mode_of(config) == MODE_ENTITY` | `grid_fee.reads_entity` returns `True` for `MODE_ENTITY` (check `config_flow_steps.py`) |
| `NB-071` | `optimizer.py:1454` | `GUARD_OFF` | `if hit is not None:` | `_memoized_value_and_gradient` reuses cached `(val, grad)` (call count `1` vs `3`) |
| `NB-072` | `optimizer.py:1456` | `RETURN_DEL` | `return hit` | `_memoized_value_and_gradient` returns hit without recompute |
| `NB-073` | `optimizer.py:1459` | `GUARD_OFF` | `if len(memo) > _EVAL_MEMO_MAX_ENTRIES:` | `_memoized_value_and_gradient` caps memo at `_EVAL_MEMO_MAX_ENTRIES` (`D3-s1-71`) |
| `NB-082` | `optimizer.py:5103` | `RETURN_DEL` | `return None` | Equivalent (trailing `return None` -> `pass` in `_preceding_off`) |
| `NB-084` | `optimizer.py:5437` | `GUARD_OFF` | `if self._price_known is None:` | `_price_known_list` handles `self._price_known is None` |

## D3.M5 Resource Use

- Closure scripts touching the 12 `D3-s1` files: `40`, sum of `tests/closures_recorded/` seconds = `18067.1s` (note: `strace -f` inflated for several scripts, severely underestimated for `env_drift.py`=`1.2s` and `golden.py`=`0.8s`).
- Highest recorded scripts: `entities.py` (`4064.8s`), `features.py` (`3182.7s`), `stress.py` (`2826.0s`, excluded during fan-out), `features_plan.py` (`1890.8s`), `features_model.py` (`1330.7s`), `arch_score.py` (`749.7s`, triggered by `batchmath.py`/`flow_lift.py`/`thermal_model.py`).
- Low static check-per-solve scripts (`solve >= 4` and `chk/solve <= 4.0`): `tests/backtest.py, tests/edge.py, tests/golden.py, tests/optimality.py`.
- Closure width vs direct name-mentions: `batchmath.py` pulls 40 scripts (3 direct mentions), `process_worker.py` pulls 24 scripts (4 direct mentions), `flow_lift.py` pulls 40 scripts (10 direct mentions).
- Measured un-straced baseline times (`provisional: true`, shared VM): `solar_alignment.py` 1.61s, `boost_duration.py` 1.63s, `wood_advisor.py` 1.68s, `plan_view.py` 5.72s, `debug_collect.py` 5.73s, `deployment_shape.py` 6.78s, `features_cycle.py` 13.18s, `assistant.py` 24.16s, `block_duty.py` 30.41s, `manual_plan.py` 32.69s, `typing_ruler.py` 53.04s (`rc=1` under `HPO_TYPING_PYTHON`, 29 errors outside `D3-s1`), `guard_pins.py` 74.96s, `features_inputs.py` 90.76s, `features_surface.py` 240.08s (`rc=124` at print tail), `golden.py` 420.05s (`rc=124`, default `origin/main` drift).
- No-early-stop kill-overlap matrix (5 mutants x 10 fast scripts = 50 cells): 0 kills across all 50 cells (`DEBT-27`, `NB-014`, `NB-073`, `DEBT-23`, `DEBT-28`, with `deployment_shape.py` re-run cleanly from git worktree for `DEBT-23`/`DEBT-28`). Full 3,270-site matrix not taken.

## Non-Findings

- `D3-s1-01` (`coordinator.py:4615 BOOLOP`) already pinned by `tests/features.py:42198-42212` (`_wx_kept`).
- 6 stale `debt:D3-s1` entries killed by `tests/guard_pins.py`: `DEBT-20`, `DEBT-21`, `DEBT-22`, `DEBT-25`, `DEBT-29`, `DEBT-32`.
- 5 mis-attributed non-behavioral pins killed by `tests/guard_pins.py`: `NB-090`, `NB-102`, `NB-103`, `NB-104`, `NB-106`.
- 2 mathematically equivalent sites: `DEBT-33` (`thermal_model.py:1821`), `NB-082` (`optimizer.py:5103`).
- Comment-only null control survived (`killed=0`); `env_drift.py --all` baseline clean (57/57); `unrecorded=0` in `D3-s1`.

## Leads (Outside D3-s1 Cells)

- `D3-s3`: `tests/closures_recorded/tests/env_drift.py.json` (1.2s) and `golden.py.json` (0.8s) severely underestimate actual runtime (`324.4-468.0s*`); `golden.py` default `GOLDEN_REF=origin/main` runs uncached drift.
- `D3-s3`: `tests/mutation_table.py` accepts non-behavioral drivers (`typing_ruler.py`, `structure.py`, `harness_headers.py`) as `killed_by` and keys dispositions per anchor rather than per rewrite (17 multi-site triaged anchors in `D3-s1`).
- `D3-s2`: `services.py` (10 mypy errors under `HPO_TYPING_PYTHON`, `mypy 2.4.1`, `homeassistant 2026.12.4`).
- `D3-s3`: `config_flow.py` (13) and `assistant_flow.py` (4) mypy errors under `HPO_TYPING_PYTHON`.
- `D3-s4`: `repairs.py` (2) mypy errors under `HPO_TYPING_PYTHON`.

## Unfinished / Carried Forward

- `D3.M2`: 3,218 of 3,270 `D3-s1` sites not mutated and re-driven; slower closure scripts (`features.py`, `entities.py`, `features_{actuation,dhw,inputs,model,plan,surface}.py`, `finite_boundary.py`, `optimality.py`) not run per mutant.
- `D3.M3`: Quiet-window `GATE_SCOPE=full GOLDEN_MODE=drift` gate owed for top six survivors.
- `D3.M4`: Remaining 3,218 un-driven sites not individually answered.
- `D3.M5`: Full 3,270-site kill-overlap matrix not taken; `tests/stress.py`, `edge.py`, `backtest.py` excluded during fan-out; wall/CPU times provisional.
