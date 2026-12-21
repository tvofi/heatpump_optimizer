On a wood-tank coil, descended arms (`both`, `operand`, `unpriced`) now ship their own self-priced hot-water round without `_co_optimize` coil replans and without any structural or D9 budget raise. Implements approved zero-raise design `5b13f25a883e` (`origin/design/r11-zero-power-builds-t3`, approved by `f4d4afaabc8c`), superseding prior blocked handoff `3cc8656440` (`4ae7c14997`). Unblocks `R11-COLD-RANK-BOUND-REMEASURE` (`#4289`) and closes the `T3` and `features_model.py` `P1` descended coil-arm pricing drift (`1.1728 K / 0.009930 kW` on non-AVX512 runners per `BLOCKED.md` `6d20f7c8`, `3.6444 K / 0.035879 kW` under synthetic `S0` drift on `e44d291e34`).

The shape:
- `_coopt_due(arm, wood)` (`arm == _OFF or wood is None`) skips `HeatPumpOptimizer._co_optimize` on descended coil arms inside `_optimize_with_dhw`'s `arm_through` while keeping `_optimize_with_dhw` cyclomatic complexity at `15` and `_co_optimize` untouched (preserving all 8 `_co_optimize` ledger pins).
- `_published_walk` keeps `if arm != _OFF or wood is None:` intact (preserving `_published_walk.GUARD_OFF.255b914a` and siblings) and dispatches `wood is not None` (`arm != _OFF`) to `_self_priced_descent`.
- `_self_priced_rounds(opt, h, planner, space_of, p_max, plan, ban)` runs up to `_SELF_PRICED_ROUNDS` rounds holding `_co_optimize`'s `pinned` mask and `ban`, breaks before `space_of` on `np.array_equal(built.schedule, dhw)` (still recording `opt._dhw_requirement`, `avail=opt._space_avail`, and `score=None`), and never withdraws (`_BOTH` fallback).
- `_self_priced_descent` runs Loop A, passes `wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1])` to `_avoid_priced_switches` (3-tuple return and positional args unchanged; optional `wood_temps: np.ndarray | None = None`), runs Loop B with `ban` carried if adopted, compares via `_hot_water_better` using `float(objective(*plan[:2], None, avail))` when `score is None`, and restores `kept.avail` and `kept.requirement` when `kept` holds.
- LOC payments in `custom_components/heatpump_optimizer/optimizer.py` (drop orphaned `_MULTI_START_SOLVES` comment, drop two unused weather locals in `_optimize_space_only`, inline single-use `_space_breach_due`, compact multi-line argument/unpack wrappings in `_build_space_power_caps`, `_publish_breach_reports`, `_tighten_buffer_caps`, `_repair_throttled_buffer_caps`, `_optimize_space_only`, and `_replay_end_state`) lower `module_excess_loc` (`21579 -> 21575`) and `class_excess_loc` (`16606 -> 16571`) below `origin/main` `41015b806c`.
- Added D12 descended-arm, off-arm byte-identity, synthetic `S0` drift, non-convergence, candidate adoption, `score is None` `objective(*plan[:2], None, avail)` fallback, and pin/convergence boundary checks in `tests/features_plan.py`; updated `docs/how-it-works.md` (`comment_ratchet` C5 `<= 40` words per sentence).

Closes no issue: the group's source is `BLOCKED.md` at `6d20f7c8` and roster carries 6 and 9 of `R11-NIGHTLY-COLD-RANK`; unblocks `#4289` and closes the `T3` coil-descent flake observed on `#4282`.

## Head

`8a554e60bca1937ef03d4056311ede512af8fa81` (measured at `2026-12-14T15:53:06Z` against `origin/main` `41015b806c54db1669df30722ff1dbfefd7dd947`).

## Architecture score

- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- Zero `structure.py` and zero `COST_BUDGETS` raises (`python3 tests/structure.py --record`: `class_excess_loc 16606 -> 16571`, `module_excess_loc 21579 -> 21575`, `functions_cc_over_15 25 <= 25`, `duplication_copies 3 <= 3`, `in_function_copies 10 <= 10`).

## Mutation proof

- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --timeout 1800 --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:484 LINE_REVERT' --mutant 'custom_components/heatpump_optimizer/optimizer.py:2232 GUARD_OFF' --cmd 'python3 tests/features_plan.py'`:
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:484 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:2232 GUARD_OFF: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/guard_pins.py,tests/features_plan.py --jobs 4` and `--scripts tests/features_plan.py --jobs 4` (pre-merge commit `13736e8799`, ledger pins carried cleanly across `origin/main` merge `8a554e60bc`): all 11 newly added mutant sites in `optimizer.py` are killed and pinned under `tests/mutation_ledger/killed_by/optimizer.py/` (`0` dropped pins, `0` new unpinned sites per `tools/pr/ci_predict.py --base origin/main`).

## Null control

- At `origin/main` `e44d291e34`: `P1` ships `P=_co_optimize B=_co_optimize Q=_co_optimize` (`0.0000 K` on arm64 macOS; `1.1728 K / 0.009930 kW` FAIL on non-AVX512 x86 per `BLOCKED.md` `6d20f7c8`); under synthetic `S0` warm-start drift (`warm_start is None` scaled `0.25x`), base FAILS `P1` at `3.6444 K / 0.035879 kW` (`P=_co_optimize`). At `HEAD` `8a554e60bc`, both plain and `NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512CD,AVX512BW,AVX512DQ,AVX512VL` pass `P1` (`0.0000 K / 0.000000 kW`, `P=_self_priced_rounds`) and `T3` (`0.0000 K / 0.000000 kW`), and synthetic `S0` drift passes at `0.0015 K / 0.000001 kW` (`P=_self_priced_rounds`).
- Off-arm and coil-absent solves stay byte-identical: `tests/features_plan.py` pins `_coopt_due("off", ...)`, `_coopt_due("both", None)`, `_co_optimize` running only for `"off"` on `wood_coil` without `pinned` demand, and `"off"` matching `T1` bit for bit; `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` reports 55 of 56 scenarios byte-identical and `1 MAY-DRIFT SCENARIO(S) MOVED, plan only` (`wood_coil`, 98 leaves, already `# may-drift`).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 340 FEATURE CHECKS (PLAN SEAM) PASSED` (plain and `NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512CD,AVX512BW,AVX512DQ,AVX512VL`).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 194 FEATURE CHECKS (MODEL SEAM) PASSED` (plain and `NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512CD,AVX512BW,AVX512DQ,AVX512VL`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`0` mypy errors).
- `python3 tests/comment_ratchet.py --base origin/main`: `RESULT base=41015b806c54 files=229 long_units_base=2262 long_units_head=2261`, `comment_ratchet: OK`.
- `python3 tests/structure.py`: `class_excess_loc=16571` (`-35` vs `16606`), `module_excess_loc=21575` (`-4` vs `21579`), `functions_cc_over_15=25`, `duplication_copies=3`, `in_function_copies=10`, `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`; `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`: `cpu_ratio 761.8102` (budget `1064.6876`), `peak_kib 2915.0` (`<= 3740.0`), `loop_cpu_ratio 0.1872` (`<= 0.2275`), `ref_ms 30.5950`, `loop_ref_ms 142.3695`, `seconds 2041.8`, all 8 invariant counts `0`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 41015b806c54 (a data-file read is not seen)`.
- `grep -n "_dhw_coil_wood_forecast\|def _co_optimize" custom_components/heatpump_optimizer/optimizer.py` (7 sites, all dispositioned):
  - `:485`: `_avoid_priced_switches` candidate build — uses handed `wood_temps` (Loop A's walk forecast on descended coil arms), zero-power forecast elsewhere (closed).
  - `:2181`: `_self_priced_rounds` build — self-prices descended coil arms at `forecast(walked[2], walked[1])` (closed).
  - `:2206`: `_self_priced_descent` candidate pass — hands `_avoid_priced_switches` Loop A's `forecast(kept.walked[2], kept.walked[1])` (closed).
  - `:2239`: `_published_walk` (`_OFF`) loop build — unchanged, self-priced for `_OFF` (already guarded, D0-s3-02).
  - `:4295`: `def _co_optimize` — untouched, preserves all 8 ledger pins (already guarded).
  - `:4328`: `_co_optimize` coil replan read — skipped on descended coil arms via `_coopt_due(arm, entry_wood)` in `arm_through` (closed).
  - `:5962`: `_optimize_with_dhw` entry build — seed only on coils, never shipped by descended coil arms (closed).

## Red checks

none

## Unpinned sites

none

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json` (`R11-COLD-RANK-BOUND-REMEASURE`): unblocked once this PR merges (`_off_breaches_hot_water` reads descended `dhw_shortfall_k`, which moves on coil fixtures while the all-off arm's walk stays byte-identical; re-measure at its merge base). Carry: R11-COLD-RANK-BOUND-REMEASURE
- `dev/programme/rosters/wave-r11-groups.json` (`R11-NIGHTLY-COLD-RANK`, zero-power-builds, roster carries 6 and 9): received and closed by this group; clamped non-coil pricing is covered by the clamped+priced-stops descended row. Carry: dismissed: received and closed by this group

## Friction

- `gate-scoping`: cost: `prepr.sh` ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` on macOS per `fixer.md` step 5 and `PROMPT.md` (`derive_closures.sh` is Linux-only per `gate-scoping.md`; GitHub Actions `closures-autofix` owns any closure update); full `mutation_table.py --pin-killed` hit pre-existing macOS host baseline mismatches in `tests/stress.py` (`shoulder` `4.67` vs `3.96` identical to `origin/main` `e44d291e34`, macOS `ru_maxrss` vs Linux budgets) and `tests/optimality.py` (`summer_negative|shoulder` gap `0.0000%`), so `--pin-killed` ran with `--scripts tests/guard_pins.py,tests/features_plan.py` where all 11 new sites were killed and pinned. Carry: dismissed: scoped prepr and host-scoped pin-drive per gate-scoping.md and fixer.md

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
