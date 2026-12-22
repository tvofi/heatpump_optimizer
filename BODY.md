Implement Round 12 group `R12-SEAM-test-gates` per `origin/design/r12-seam-test-gates` (`fc1903ca90ccc9c9bcfdfeaf24390688c5446a0c`) and `origin/design-verdict/R12-SEAM-test-gates` (`9773f9a1604a8d204150935524e008c082bd4baa`), over base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`. Zero production files, `VERSION`, `manifest.json`, or `RELEASE_NOTES.md` are edited.

Closes #4591
Closes #4592
Closes #4593
Closes #4594
Closes #4583
Closes #4584
Closes #4573
Closes #4574
Closes #4555

### Summary of changes

- **`#4591` (`tests/cycle_lane.py`, `tests/cycle_budgets.json`):** Replace the 3-diff coordinator retention reading with a least-squares slope over `TRACE_MEASURED = 60` cycles after `TRACE_WARMUP = 150` cycles (past `accuracy.py`'s `lead_pending[-512:]` cap, which saturates at cycle 103 under `FROZEN_NOW`), storing readings in `array.array("q", ...)` and reusing `stress.retained_slope_b_per_solve`. Keep `WARMUP, MEASURED = 1, 4` for `trace=False`, switch `_inline_run` to cyclic replay indexing (`_C["replay_idx"] % len(_C["replay"])`, `dr-1`), skip `sys.setprofile` during `trace=True` (loop calls are discarded there), and tighten `RETAIN_FLOOR_B` from `16384` (`82.1x` B4) to `512` (`2.57x` B4, enforced against `RETAIN_FLOOR_MAX_B4_FACTOR = 3.0` in `run()`).
- **`#4592` (`tests/cycle_lane.py`, `tests/cycle_budgets.json`):** Widen `_profile` from `coordinator.py` to all package frames matching the resolved package directory prefix (`os.path.dirname(os.path.abspath(cm.__file__))` normalized with trailing `/`, matching `stress.production_calls`) while `not _C["in_solve"]`, preventing checkout paths containing `/heatpump_optimizer/` from counting non-package files (R2 fix for review block `eaeed256`). Add `check_profile_filter()` called from `run()` to pin exclusion of checkout-path and sibling-prefix frames and inclusion of package frames. Update docstring to note `sys.setprofile` misses C/numpy call sites (`dr-2`). Re-record `tests/cycle_budgets.json` via `tests/cycle_lane.py --record`.
- **`#4594` (`tests/stress.py`, `tests/cycle_lane.py`, `dev/audit/harnesses/d9_retention_arm.py`, `tests/closures.json`):** Merge `origin/prework/r12/4594` (`664cdaa277`) cleanly into `origin/main` (matching `PREWORK.md` owed item 1 and `fixer.md` merge rule; `ADR-R12-020` rebase wording reconciled in favour of merge), delete `PREWORK.md` (`dr-4`), import `sys` and read `sys.argv` instead of `os.sys.argv` in `d9_retention_arm.py` `HOOK` (R2 cleanup), and apply the two `INERT READS` entries for `dev/audit/harnesses/d9_retention_arm.py` via `ci_predict.py --apply-inert`.
- **`#4593` (`tests/stress.py`):** Extend `CALLS_PROBE_DRIVER` with `import numpy as np`, `from heatpump_optimizer.thermal_model import ThermalModel`, and a warm-start solve on a fresh `ThermalModel(run["params"])` seeded with `warm_opt._prev_shipped_plan = np.asarray(run["result"].power_schedule, dtype=float).copy()` (`dr-3`), leaving `build_case`'s signature and cold keys untouched. Add `project_warm_calls` preserving `{"unbuildable": ...}` so new scenarios route to `only_here` in both `calls_drift` and `work_drift_compare` (filtering `work_drift_compare` inputs to rows containing key `"warm"`, `dr-9`), plus self-tests.
- **`#4583` (`tests/replay.py`):** Emit `"state_class"` from `sweep`, add `"state_class": None` default in `controls()`, add pure per-cycle `inv_state_class(records, table=None)` importing `DEVICE_CLASS_STATE_CLASSES` directly when `table is None` (skipping unavailable, non-`sensor.`, or missing `device_class`/`state_class` to preserve `ValveTargetRecommendationSensor`), add post-loop `total_increasing_offenders(pub_series, total_increasing_ids)` (catching drops across `None` gaps and permitting `0.0` resets), wire `"state_class"` into `results`, and add `control:state_class` and `control:total_increasing`.
- **`#4584` (`tests/replay.py`):** Add `"temperature_delta": {"°C", "°F", "K"}` to `UNITS_FALLBACK` (verified against real Home Assistant `DEVICE_CLASS_UNITS[SensorDeviceClass.TEMPERATURE_DELTA]` = `{'K', '°F', '°C'}`, `dr-7`), refuse missing `device_class` rows in `inv_unit` outside `monetary` and `binary_sensor.*`, and extend `control:unit`.
- **`#4573` (`tests/closure.py`, `tests/entities.py`):** Track `("python", "node")` children in `strace_files` when `inert=False`, keeping `("python",)` when `inert=True` so node policy linters do not flood `inert_reads`. Update `_load_recording` docstring (`dr-5`) and the `tests/entities.py` pin (expecting `tests/card.mjs` in non-INERT reads and excluding INERT `dev/governance/rules/claim-files.md` from `inert_reads`). `tests/closures.json` `tests/doc_claims.py` update is left to Linux CI `closures-autofix` (`dr-5`).
- **`#4574` (`tests/mutation_table.py`, `tests/entities.py`):** Add header-level `EXCEPT_OFF` (271 sites, 0 syntax errors, bare `except:` handled explicitly without slicing `node.type`, skipping only trailing sole bare-`raise` handlers of an `ast.Try`, `dr-11`) and `WHILE_OFF` (23 sites, 0 syntax errors, including `optimizer.py:499` walrus `while` preserving outer parens as `while (False):`, `dr-11`) in `LISTED` only (keeping `RATCHETED` and `tests/mutation_budgets.json` untouched). Document `ast.Assert` (22 total, 19 dark: 14 `is not None` including `assistant.py:231`, plus 5 invariants at `assistant.py:228,234,240`, `pv_forecast.py:289`, `replay_doc.py:442`, `dr-10`) on the declared not-reached list.
- **`#4555` (`tests/env_drift.py`, `dev/governance/rules/claim-files.md`, `.claude/rules/claim-files.md`, `.cursor/rules/claim-files.mdc`, `tests/entities.py`):** Pass `base_map` into `_stamp_emptied_side` and allow `not their_map or (bool(base_map) and base_map.keys().isdisjoint(their_map))` (and symmetrically for `our_map`) so empty-base differing-stamp merges stay refused (`tests/entities.py:27508`) while a non-empty base cleared by a release stamp accepts disjoint post-stamp claims. Update `merge_claim_file` docstring to match post-`#4555` post-stamp claim behavior (R2 cleanup). Update `dev/governance/rules/claim-files.md` and regenerate both `.claude/rules/claim-files.md` and `.cursor/rules/claim-files.mdc` via `node tools/policy/rules_sync.mjs` (`dr-6`). Flip disjoint post-stamp pins in `tests/entities.py` to merge and add refusal pins for a retained base claim and conflicting edits to a post-stamp scenario.

### Open owner decisions (pending `@tvofi` approval before merge)

1. **`#4555` policy rule (`dev/governance/rules/claim-files.md`, `tests/env_drift.py`, `tests/entities.py`):** Implemented disjoint post-stamp claim merges when `base_map` is non-empty (`not their_map or (bool(base_map) and base_map.keys().isdisjoint(their_map))`); requires `@tvofi` CODEOWNERS approval on the policy and rule files before merging (`CLAUDE.md`).
2. **`#4574` operator tier and `ast.Assert` (`tests/mutation_table.py`):** Defaulted to option **(a)**: `EXCEPT_OFF` and `WHILE_OFF` sit in `LISTED` only (leaving `RATCHETED`, `max_unpinned_sites = 779`, `i1_handler_guards.py`, and `i1_plant.sh` flat until promotion via a preceding `p1` pin/triage PR per `dr-8`). `ast.Assert` (22 total, 19 dark) stays on the declared not-reached list.
3. **`#4593` / `#4594` scope and factor (`tests/stress.py`):** Defaulted to one retention scenario (`summer/1z/space`, `dhw=False`) as built in `origin/prework/r12/4594`, and kept warm `work_drift_compare` at `SCENARIO_WORK_FACTOR = 1.80` (catches `>= 2x` warm eval regressions; `warm.py`'s `1.0392-1.1674x` / pooled `1.0741x` perturbation passes pending CI clean-variance measurement).

### Design-review notes addressed (`dr-1` through `dr-11`)

- `dr-1`: `_inline_run` uses cyclic `_C["replay_idx"] % len(_C["replay"])`; `.pop(0)` removed.
- `dr-2`: `cycle_lane.py` docstring states `sys.setprofile` counts Python calls only, missing C/numpy calls.
- `dr-3`: `CALLS_PROBE_DRIVER` imports `numpy` and `ThermalModel` and constructs a fresh `ThermalModel(run["params"])` for the warm solve.
- `dr-4`: Merged `origin/prework/r12/4594` (`664cdaa277`) with `git merge --no-ff` (no rebase; reconciled against `ADR-R12-020`) and removed `PREWORK.md`.
- `dr-5`: Updated `_load_recording` docstring in `tests/closure.py`; Linux CI `closures-autofix` will add `tools/policy/vendor/markdown-it.min.js` to `closures["tests/doc_claims.py"]` and confirm `closures["tests/entities.py"]`.
- `dr-6`: Regenerated both `.claude/rules/claim-files.md` and `.cursor/rules/claim-files.mdc`; `node tools/policy/rules_sync.mjs --check` passed.
- `dr-7`: Verified real HA `DEVICE_CLASS_UNITS[SensorDeviceClass.TEMPERATURE_DELTA]` = `{'K', '°F', '°C'}` in `venv-ha`.
- `dr-8`: Not triggered under option (a) (`LISTED` only); a `p1` pin/triage PR precedes any promotion to `RATCHETED`.
- `dr-9`: Warm `work_drift_compare` filters rows with `"warm" in r`, excluding `unbuildable` entries from observed dicts while keeping them in baseline.
- `dr-10`: Not-reached comment states 14 `is not None` (13 narrowing + `assistant.py:231`) and 5 other construction/schema invariants.
- `dr-11`: `_except_off_line` handles `node.type is None` explicitly (`except ():`), and `tests/entities.py` pins `optimizer.py:499` walrus `while` parsing under `WHILE_OFF`.

### Alternatives rejected

- Lowering `RETAIN_FLOOR_B` without warmup/slope (`#4591`): clean 3-diff readings are `1954-3251 B/cycle`, and `lead_pending[-512:]` grows ~`950-1090 B/cycle` until cycle 103.
- Adding `prev_shipped_plan` to `build_case` (`#4593`): breaks baseline comparison in `CALLS_PROBE_DRIVER`.
- Hardcoding a `STATE_CLASSES_FALLBACK` table (`#4583`): duplicates `DEVICE_CLASS_STATE_CLASSES`.
- One-line `HANDLER_RERAISE` (`#4574`): leaves 55 of 271 handlers dark.
- Unconditional different-stamps merge (`#4555`): would merge retained base claims or empty-base differing-stamp claims.

## Head

`24a8d21fa8bfa50b20b1700d6570c3f4cf4aedf5` builds one R2 fix commit on `1c051007cb56818ae1a861b891488b1c513f8d50` (curing review block `eaeed256` on `tests/cycle_lane.py` `_profile` checkout-path matching and adding `check_profile_filter()`, plus non-blocking cleanups in `dev/audit/harnesses/d9_retention_arm.py` and `tests/env_drift.py`).

Prior heads: `1c051007cb56818ae1a861b891488b1c513f8d50` added `dev/programme/delivery/4817.md`; `7d2bf8593b953874504b0485359c16975b6910a7` merged `origin/main` `80bd02f88e` into authored code head `47453d44af1d763318cc159c4e58ca650e404f0b`.

24a8d21fa8bfa50b20b1700d6570c3f4cf4aedf5

## Raise justification

This PR re-records `tests/cycle_budgets.json` via `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py --record` (last recorded at `4504dd9856`). Zero production code is changed. R2 leaves `tests/cycle_budgets.json` untouched (`recorded_at: a91ddd3f5e`) because resolved-prefix readings match the record across all 5 scenarios (`ALL 25 checks PASSED`; `loop_calls` `8625/8710/9065/8703/9065` vs `8621/8716/9071/8709/9071`).

- `loop_calls` (5 scenarios: `2436-2448 -> 8621-9071`): `#4592` widens `_profile` from `coordinator.py` (~33.5% of package calls) to all `heatpump_optimizer` package frames (100% of calls). The rise is the widened measurement scope, not a code regression; simultaneously `retained_b_per_cycle` drops from `2043-2985` to `32-87` and `RETAIN_FLOOR_B` tightens from `16384` to `512` (`#4591`).
- `payload_b` (5 scenarios: `86417-90360 -> 87349-94345`, +1.1% to +4.4%): reflects `origin/main` growth between `4504dd9856` and `8178ae9f36` (captured verbatim by `--record`; unchanged between baseline `lane.py clean` at `8178ae9f36` `87348-94345` and head `87349-94345`).

Payments tried: keeping `_profile` restricted to `coordinator.py` (leaves `#4592` open, blind to 66.5% of package calls); editing `loop_calls` alone without `--record` (mixes two base SHAs in `tests/cycle_budgets.json`, where `recorded_at` describes one measurement). No production refactoring exists because zero production code changed.

Architecture score: dS +0.0000 NULL

## Approval

Pending `@tvofi` approving GitHub review before merge (`CLAUDE.md` policy rule and `.github/CODEOWNERS` for `dev/governance/rules/claim-files.md`, `.claude/rules/claim-files.md`, `.cursor/rules/claim-files.mdc`, `tests/closure.py`, `tests/env_drift.py`, `tests/mutation_table.py`, `tests/stress.py`, plus `budget-raise-gate` on `tests/cycle_budgets.json`). Not yet approved at handoff.

## Mutation proof

`tools/audit/seat/mutant_run.py` draws nothing under `tests/`; every change is verified with hand mutants (in-memory replacements, never committed) plus `origin/prework/r12/4594`'s two retention hand mutants:

- M1 (`#4555`, `tests/env_drift.py` `isdisjoint(their_map)` -> `not their_map`): disjoint post-stamp merge refused -> KILLED.
- M2 (`#4555`, `tests/env_drift.py` `isdisjoint(their_map)` -> `True`): retained base claim merged -> KILLED.
- M3 (`#4573`, `tests/closure.py` `prefixes` -> `("python",)`): `tests/card.mjs` missed -> KILLED.
- M4 (`#4573`, `tests/closure.py` drop `inert` gate on `node`): `LICENSE` leaks into `inert_reads` -> KILLED.
- M5 (`#4574`, `tests/mutation_table.py` disable `EXCEPT_OFF`): 0 sites emitted -> KILLED.
- M6 (`#4574`, `tests/mutation_table.py` disable `WHILE_OFF`): 0 sites emitted -> KILLED.
- M7 (`#4574`, `tests/mutation_table.py` `node.handlers[-1]` -> `node.handlers[0]`): non-trailing shield skipped -> KILLED.
- M8 (`#4583`, `tests/replay.py` drop `val != 0.0` reset): reset `[0.83, 0.0, 0.12]` flagged -> KILLED.
- M9 (`#4583`, `tests/replay.py` fail on `state_class is None`): `temperature`+`None` flagged -> KILLED.
- M10 (`#4584`, `tests/replay.py` revert `allowed is None` refusal): `mystery` class skipped -> KILLED.
- M11 (`#4591`, `tests/cycle_lane.py` `RETAIN_FLOOR_B = 16384`): floor cap raised `RuntimeError: RETAIN_FLOOR_B 16384 exceeds 3.0x B4 (598.5)` -> KILLED.
- M12 (`#4593`, `tests/stress.py` drop `unbuildable` preservation in `project_warm_calls`): new scenario landed in `unmetered` -> KILLED.
- M13 (`#4594`, `tests/stress.py` `retention_over_budget` `>` -> `<`): `73.0` flagged over, `2130.8` passed -> KILLED.
- M14 (`#4592` R2, `tests/cycle_lane.py` `_profile` reverted to `"/heatpump_optimizer/" in frame.f_code.co_filename.replace("\\", "/")`): `check_profile_filter()` raised `AssertionError: _profile('/ci/work/heatpump_optimizer/heatpump_optimizer/tests/hastub/homeassistant/util/dt.py', in_solve=False) counted 1, want 0` -> KILLED.
- Prework `#4594` (carried from `PREWORK.md`): `held.append(...)` -> `pass` read `78.8` (`retention_over_budget(78.8)` False) -> KILLED.

## Null control

- `tests/cycle_lane.py` clean arm (`winter/1z/space`): `retained_b_per_cycle=19` (limit `512`), `loop_calls=8621`, `lane_fails 0`. R2 full run at `24a8d21fa8`: `winter/1z/space` `retained_b_per_cycle=50` (limit `512`), `loop_calls=8625` (`record=8621`), `ALL 25 checks PASSED`; `check_profile_filter()` `7/7` passed; `dual_profile` simulated checkout-path control over `winter/1z/space` (5 cycles): `new_total_5cycles=42999`, `old_sim_total_5cycles=43973`, `excluded_delta_5cycles=974` (`tests/hastub/homeassistant/util/dt.py` `844`, `issue_registry.py` `50`, `tests/harness.py` `31`, `tests/cycle_lane.py` `25`, `storage.py` `13`, `update_coordinator.py` `10`, `event.py` `1`).
- `tests/stress.py --memory-retain` unperturbed `summer/1z/space`: `slope_b=73.0` (`< 199.5` B4), `perturbed_slope_b=2130.8` (`> 199.5`), `optimize_calls=470`.
- `warm.py` identity wrapper at `8178ae9f36`: `warm_cells_moved=0/20`, cold counts/plans bit-identical.
- `replay_metadata.py` (`synthetic-dhw-only.json`, `--step-minutes 60`): `replay_offenders=0`, `state_class_legal=0`, `total_increasing=0`, `unit_unjudged=4` (only unitless `binary_sensor.*` classes). `replay.controls()`: `48` controls, `0` failed.
- `closure.strace_files` python-only child driver: `escaped_null_noninert=[]` at both ends.
- `mutation_table.py` (`EXCEPT_OFF`, `WHILE_OFF`): `ast.parse` passes all `271 + 23` sites; `i1_handler_guards.py` stays flat under option (a) (`231/271`, `5/23`, `19/22`, `dark_if_null=0/4379`).
- `N-stamp-claim-conflict/detect.py`: disjoint post-stamp merges pass while empty-base differing-stamp merges, retained base claims, and conflicting edits to one new scenario stay refused.
- `tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.

## Figures

- `PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/N-stamp-claim-conflict/detect.py --repo .` (sha1 `715d3028676242e2f12292bb2c1a0f21e7a396cf`, from `r12pre/find/D14-k1`): base `8178ae9f36` `RESULT seams=14 instances=4` -> head `RESULT seams=14 instances=0`.
- `PYTHONPATH=tests/hastub python3 $EXPORT/i2_node_child.py` (sha1 `8855f913687ec7c4aabb1a5269d5955bb18ee8e5`, from `r12pre/find/D14-k2` findings) and `strace_files` check: base `escaped_baseline=1` (`tools/policy/vendor/markdown-it.min.js`) -> head `escaped_node_noninert: []`, `escaped_null_noninert: []`.
- `bash $EXPORT/i2_plant.sh` (sha1 `f476a7195cd7610190071924f5b8b493eb7c8aef`, from `r12pre/find/D14-k2` findings): base `node_child_read rc=0` -> head `node_child_read rc=1` (`UNDER-SCOPED`), `python_child_read rc=1`, `unplanted rc=0`.
- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 $EXPORT/dev/audit/rounds/round12/D14/k3/replay_metadata.py --fixture tests/replay/synthetic-dhw-only.json --step-minutes 60` (sha1 `38a6fe04a9ad360b4bcaf8721f7b89c444303264`, from `r12pre/find/D14-k3`): base `unit_unjudged=5` (no `state_class` key in `replay_counts`) -> head `unit_unjudged=4` (only 4 `binary_sensor.*`), `replay_counts` includes `"state_class": 0`.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --list EXCEPT_OFF` and `--list WHILE_OFF`: `271 site(s) in 70 file(s), 271 unpinned, listed only`; `23 site(s) in 13 file(s), 23 unpinned, listed only`; `0` AST parse failures.
- `PYTHONPATH=tests/hastub python3 $EXPORT/lane.py clean` / `leak:8192` / `outside2x:const.finite_float winter/1z/space` (sha1 `bbf17a5af30ce411a3c3a628c8eb86629352533b`, from `r12pre/find/D9-k3`):
  - base `clean`: `retained_b_per_cycle=2663` (limit `16384`), `loop_calls=2881`, `lane_fails 0` (all 5 labels `1954-3251`, `lane_fails 0`).
  - base `leak:8192`: `retained_b_per_cycle=10630-11378` (limit `16384`), `lane_fails 0`.
  - base `outside2x:const.finite_float`: `const.py` `8655 -> 17310`, `loop_calls=2881` (unchanged), `lane_fails 0`.
  - head `clean` (`winter/1z/space`): `retained_b_per_cycle=19` (limit `512`), `loop_calls=8621`, `lane_fails 0`.
  - head `leak:8192` (`winter/1z/space`): `retained_b_per_cycle=8281` (limit `512`), `red=['retained_b_per_cycle']`, `lane_fails 1`.
  - head `outside2x:const.finite_float` (`winter/1z/space`): `loop_calls=9487` (`+866` vs `8621`, `+10.0%`, no longer bit-identical; under `RATIO = 1.5` = `12932`, so `lane_fails 0`).
- `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py --record`: `heavy_old/shoulder` `loop_calls=8709 retained_b_per_cycle=32`; `winter/1z/dhw` `8716 / 56`; `winter/1z/space` `8621 / 87`; `winter/2z/dhw` `9071 / 38`; `winter/cycle` `9071 / 62` (`recorded_at: a91ddd3f5e`).
- `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/stress.py --memory-retain '{"season":"summer","dhw":false,"two_zone":false}'`: `{"slope_b": 73.0, "perturbed_slope_b": 2130.8, "optimize_calls": 470}` vs B4 `199.5 B/solve`.
- `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 $EXPORT/warm.py` (sha1 `db8db67ebf34bdbd019a632060d9ad2f128a795c`, from `r12pre/find/D9-k3`): `base warm/cold evals ratio min=0.9548 median=1.0645 max=1.2010`; `perturbation(warm candidate x2) warm pooled evals ratio=1.0741 warm_cells_moved=20/20 per-cell evals min=1.0392 max=1.1674`.
- `stress.CALLS_PROBE_DRIVER` 2-scenario smoke: `summer/1z/space` cold `44` / warm `48` (`obj_diff=0.0`); `summer/1z/dhw` cold `62` / warm `66` (`obj_diff=0.0`).
- `tests/cycle_lane.py` R2 full run (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`): `winter/1z/space` `solves=1 payload_b=87336 retained_b_per_cycle=50 yields=529 loop_calls=8625`; `winter/1z/dhw` `2 / 90252 / 58 / 890 / 8710`; `winter/2z/dhw` `1 / 94021 / 22 / 762 / 9065`; `heavy_old/shoulder` `1 / 90745 / 44 / 397 / 8703`; `winter/cycle` `1 / 94020 / 21 / 762 / 9065`; `ALL 25 checks PASSED` (record unchanged at `recorded_at: a91ddd3f5e`).
- `tests/cycle_lane.py` R2 `check_profile_filter()` + `dual_profile` checkout-path control (`winter/1z/space`, 5 cycles): `HEAD: PASS (7/7 cases)`; mutant old substring predicate `KILLED`; `new_total_5cycles=42999 old_sim_total_5cycles=43973 excluded_delta_5cycles=974` (`tests/hastub/homeassistant/util/dt.py` `844`, `tests/hastub/homeassistant/helpers/issue_registry.py` `50`, `tests/harness.py` `31`, `tests/cycle_lane.py` `25`, `tests/hastub/homeassistant/helpers/storage.py` `13`, `tests/hastub/homeassistant/helpers/update_coordinator.py` `10`, `tests/hastub/homeassistant/helpers/event.py` `1`).
- `tests/env_drift.py` R2 `#4555` truth table (`merge_claim_file` / `merge_claim_decision`, 8 cases): `ENV_DRIFT #4555 TRUTH TABLE: 8/8 PASSED`.
- `dev/audit/harnesses/d9_retention_arm.py` R2 `HOOK` AST compile + stubbed `--memory-retain` exec check: `HOOK ok`, `HOOK EXEC (with --memory-retain): wrapped OK`.
- `python3 tests/structure.py` (R2): `STRUCTURE RATCHET PASSED`.
- `python3 tests/comment_ratchet.py` (R2): `long_units_base=2255 long_units_head=2255`, `comment_ratchet: OK`.
- `python3 tests/closure.py no-copies` (R2): passed.
- `node tools/policy/rules_sync.mjs --check` (R2): `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `python3 -I tools/audit/seat/tmp_paths.py --check` (R2): `0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/ref_privacy.py --check` (R2): `664 line(s) added since 80bd02f88e8a judged, 0 refused`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against 8178ae9f363a`.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: FULL` (`tests/closure.py` changed).
- `prework/r12/4594` carried figures (`PREWORK.md`, base `346ae68de9`): `retain.py` sha1 `a6b6f45540a61eab4079aa36fff28e73c71d7872` flat by design (`probe_leak2k_verdicts=[pass, pass, pass]`); `d9_retention_arm.py` `null=16.2 pass`, `leak2k=2119.0 over`, `pos1m=1048661.7 over`, `470` calls/arm. (On this cloud VM under shared load, 3-way parallel `d9_retention_arm.py` timed out at 600 s; single-arm `--memory-retain` completed cleanly above.)

## Red checks

- `budget-raise-gate / budget-raise-gate`: red at prior head `1c051007cb56818ae1a861b891488b1c513f8d50` (`10` measurement-scope raises in `tests/cycle_budgets.json`: `5` `loop_calls` raises `2436-2448 -> 8621-9071` because `#4592` widens `_profile` from `coordinator.py` to all resolved package frames, and `5` `payload_b` raises `86417-90360 -> 87349-94345` re-recorded from `4504dd9856` to `8178ae9f36`; authorized under standing `scope:all` mandate `7761231887`, answered in `## Raise justification`, `Architecture score: dS +0.0000 NULL`, pending `@tvofi` approval at the head). No cheaper detector exists because `budget-raise-gate` intentionally requires owner approval on any `*_budgets.json` raise.
- `tests / fast (3.14, 2/4)`: strictly inherited (`tests/features_model.py`, introduced by `#4812`).
- Other concluded reds on prior head `1c051007cb56818ae1a861b891488b1c513f8d50` (CI runs against the synthetic merge with `origin/main` `08797b8b9d`): `tests / nightly-status` (`mutation-ledger-plan, mutation-nightly, nightly-ha (floor)` failed in a verification dispatch 1 night ago), `tests / fast (3.14, 1/4)` (`tests/case_select.py run tests/entities.py --sample` citing `tests/features.py` span `R12-SEAM-learners-sysid` from `origin/main`), `tests / fast (3.14, 3/4)` (1 unrelated shard failure; `replay_doc.py` / `debug_replay.py` seams), `tests / fast (3.14, 4/4)` (`deployment_shape.py` `line 5999: fn does not resolve`; `tests/cycle_lane.py` passed `ALL 25 checks PASSED`), and `gate` (aggregate gate reflecting the red checks above).
- `tests/closures.json`: `INERT READS` entries for `dev/audit/harnesses/d9_retention_arm.py` are applied; `closures["tests/doc_claims.py"]` update (`tools/policy/vendor/markdown-it.min.js`) is left to Linux CI `closures-autofix` per `design.md` §2.7.
- `tests/entities.py` full run hit a 600 s command timeout near the end on commit `766c6c0758` (catching the empty-base `#4555` check, fixed at `085abdd97a`, and all other modified pins passed); the `#4555` truth-table check and `#4574` block were re-run directly and passed at `085abdd97a` (`#4555` 8/8 truth table re-verified in R2). `install-away.json` full replay timed out at 600 s under shared load; `synthetic-dhw-only.json` (`24` cycles, `84` entities) and `replay.controls()` (`48` controls) passed.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

