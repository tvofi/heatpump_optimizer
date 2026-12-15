On a wood-tank coil, descended arms (`both`, `operand`, `unpriced`) now ship their own self-priced hot-water round without `_co_optimize` coil replans and without any structural or D9 budget raise. Implements approved zero-raise design `5b13f25a883e` (`origin/design/r11-zero-power-builds-t3`, approved by `f4d4afaabc8c`), superseding prior blocked handoff `3cc8656440` (`4ae7c14997`). Closes the `T3` and `features_model.py` `P1` descended coil-arm pricing drift (`1.1728 K / 0.009930 kW` on non-AVX512 runners per `BLOCKED.md` `6d20f7c8`, `3.6444 K / 0.035879 kW` under synthetic `S0` drift on `e44d291e34`) and absorbs merged `origin/main` (`#4154`, `#4289`, `#4290`, `#4293`).

The shape:
- `_coopt_due(arm, wood)` (`arm == _OFF or wood is None`) skips `HeatPumpOptimizer._co_optimize` on descended coil arms inside `_optimize_with_dhw`'s `arm_through` while keeping `_optimize_with_dhw` cyclomatic complexity at `15` and `_co_optimize` untouched (preserving all 8 `_co_optimize` ledger pins).
- `_published_walk` keeps `if arm != _OFF or wood is None:` intact (preserving `_published_walk.GUARD_OFF.255b914a` and siblings) and dispatches `wood is not None` (`arm != _OFF`) to `_self_priced_descent`.
- `_self_priced_rounds(opt, h, planner, space_of, p_max, plan, ban)` runs up to `_SELF_PRICED_ROUNDS` rounds holding `_co_optimize`'s `pinned` mask and `ban`, breaks before `space_of` on `np.array_equal(built.schedule, dhw)` (still recording `opt._dhw_requirement`, `avail=opt._space_avail`, and `score=None`), and never withdraws (`_BOTH` fallback).
- `_self_priced_descent` runs Loop A, passes `wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1])` to `_avoid_priced_switches` (3-tuple return and positional args unchanged; optional `wood_temps: np.ndarray | None = None`), runs Loop B with `ban` carried if adopted, compares via `_hot_water_better` using `float(objective(*plan[:2], None, avail))` when `score is None`, and restores `kept.avail` and `kept.requirement` when `kept` holds.
- LOC payments in `custom_components/heatpump_optimizer/optimizer.py` (drop orphaned `_MULTI_START_SOLVES` comment, drop two unused weather locals in `_optimize_space_only`, inline single-use `_space_breach_due`, compact multi-line argument/unpack wrappings in `_build_space_power_caps`, `_publish_breach_reports`, `_tighten_buffer_caps`, `_repair_throttled_buffer_caps`, `_optimize_space_only`, and `_replay_end_state`) lower `module_excess_loc` (`21576 -> 21571`) and `class_excess_loc` (`16599 -> 16563`) below `origin/main` `36117e2512`.
- Added D12 descended-arm, off-arm byte-identity, synthetic `S0` drift, non-convergence, candidate adoption, `score is None` `objective(*plan[:2], None, avail)` fallback, and pin/convergence boundary checks in `tests/features_plan.py` (adapted `_cr_off_id` and `_CR_DESC` to `#4289` removing `_off_breaches_hot_water`); updated `docs/how-it-works.md` (`comment_ratchet` C5 `<= 40` words per sentence).

Closes no issue: the group's source is `BLOCKED.md` at `6d20f7c8` and roster carries 6 and 9 of `R11-NIGHTLY-COLD-RANK`; closes the `T3` coil-descent flake observed on `#4282` (`#4289` already merged).

## Head

`9a52161f584819215e5d4b306e5c0782cebaf436` (measured against merge base `36117e2512a85a136f29138249daec0eb7dd6fa9` / `#4290`, clean `git merge-tree` against `origin/main`). Incorporates prior authored code head `8a554e60bca1937ef03d4056311ede512af8fa81`, delivery row `7ee7b17b5a65d9debf5b5f71610722719e332e69` (`dev/programme/delivery/4296.md`), CI main merges `546600ef307ebcf433d233f8bc94280399899dc3`, `1398182daa6382250383c7a98d1a1daef5476880`, and `5e48864de82619e097c51fc5f9161f144a9eefc2`, compacts `HeatPumpOptimizer._build_space_power_caps` parameter wrapping by `-3` LOC in `custom_components/heatpump_optimizer/optimizer.py` (fixing the `ledgermerge` `+2` LOC overshoot with zero AST/logic change), adapts `_cr_off_id` and `_CR_DESC` in `tests/features_plan.py` after `#4289` removed `_off_breaches_hot_water`, and re-records `tests/structure_budgets.json` against `36117e2512a85a136f29138249daec0eb7dd6fa9` with zero budget raises.

## Architecture score

- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- Zero `structure.py` and zero `COST_BUDGETS` raises (`PYTHONPATH=tests/hastub python3 tests/structure.py --record`: `class_excess_loc 16599 -> 16563`, `module_excess_loc 21576 -> 21571`, `functions_cc_over_15 25 <= 25`, `duplication_copies 3 <= 3`, `in_function_copies 10 <= 10`, `seam_cut_total 416 <= 416`, `recorded_at 36117e2512a85a136f29138249daec0eb7dd6fa9`).

## Mutation proof

- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --diff origin/main...HEAD --list` at `9a52161f5848`: confirms probe mutants `custom_components/heatpump_optimizer/optimizer.py:484 LINE_REVERT` and `custom_components/heatpump_optimizer/optimizer.py:2222 GUARD_OFF` (`:2232` prior to `#4289` deleting 10 lines above `_published_walk`) remain drawn diff mutants untouched by the merges and signature compaction.
- Both probe mutants (`:484 LINE_REVERT` and `:2232 GUARD_OFF`, now `:2222`) were proved at authored code head `8a554e60bc` via `mutant_run.py --probe --timeout 1800 --diff origin/main...HEAD --cmd 'python3 tests/features_plan.py'` (`PROOF ... killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`), and at `9a52161f5848` `PYTHONPATH=tests/hastub python3 tests/features_plan.py` passes all `340` checks.
- All 10 retained new killed-mutant ledger pins under `tests/mutation_ledger/killed_by/optimizer.py/` carry across the merges (`0` new unpinned sites per `tools/pr/ci_predict.py --base origin/main` at `9a52161f5848`).

## Null control

- At `origin/main` `e44d291e34`: `P1` ships `P=_co_optimize B=_co_optimize Q=_co_optimize` (`0.0000 K` on arm64 macOS; `1.1728 K / 0.009930 kW` FAIL on non-AVX512 x86 per `BLOCKED.md` `6d20f7c8`); under synthetic `S0` warm-start drift (`warm_start is None` scaled `0.25x`), base FAILS `P1` at `3.6444 K / 0.035879 kW` (`P=_co_optimize`). At `9a52161f5848`, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` passes all `340` checks (including `P1`, `T3`, synthetic `S0` drift, and off-arm byte-identity) and `tests/features_model.py` passes `216/216` checks plain and `NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512CD,AVX512BW,AVX512DQ,AVX512VL`; `features_plan.py` `AVX512-off` (`340/340`) also passed at `d36f9f3cc0` prior to absorbing `#4289`/`#4290`.
- Claims hygiene: `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` reports `claims hygiene: origin/main ok`; three-dot diff of `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` against merge base `36117e2512` is empty.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 340 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 216 FEATURE CHECKS (MODEL SEAM) PASSED` (plain and `NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512CD,AVX512BW,AVX512DQ,AVX512VL`).
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `RESULT class_excess_loc=16563 count`, `RESULT module_excess_loc=21571 count`, `RESULT functions_cc_over_15=25 count`, `RESULT duplication_copies=3 count`, `RESULT in_function_copies=10 count`, `RESULT max_class_loc=7499 count`, `RESULT seam_cut_total=416 count`, `STRUCTURE RATCHET PASSED`.
- `python3 tests/comment_ratchet.py --base origin/main`: `RESULT base=36117e2512a8 files=229 long_units_base=2261 long_units_head=2260`, `comment_ratchet: OK`.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED`.
- `python3 tests/coverage_ratchet.py`: `COVERAGE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 36 script(s) run, 5 scoped out.` (`15` changed files).
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `node tests/md_tables.mjs`: `RESULT doc_files_checked=8 count`, `RESULT doc_swallowed_prose_lines=0 count`, `RESULT doc_orphaned_table_rows=0 count`, `RESULT doc_misrendered_lines=0 count`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: `RESULT enforcement_surface_files=252 count`, `RESULT uncovered_files=0 count`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 36117e2512a8 (a data-file read is not seen)`.
- `grep -n "_dhw_coil_wood_forecast\|def _co_optimize" custom_components/heatpump_optimizer/optimizer.py` (7 sites, all dispositioned):
  - `:485`: `_avoid_priced_switches` candidate build — uses handed `wood_temps` (Loop A's walk forecast on descended coil arms), zero-power forecast elsewhere (closed).
  - `:2171`: `_self_priced_rounds` build — self-prices descended coil arms at `forecast(walked[2], walked[1])` (closed).
  - `:2196`: `_self_priced_descent` candidate pass — hands `_avoid_priced_switches` Loop A's `forecast(kept.walked[2], kept.walked[1])` (closed).
  - `:2229`: `_published_walk` (`_OFF`) loop build — unchanged, self-priced for `_OFF` (already guarded, D0-s3-02).
  - `:4285`: `def _co_optimize` — untouched, preserves all 8 ledger pins (already guarded).
  - `:4318`: `_co_optimize` coil replan read — skipped on descended coil arms via `_coopt_due(arm, entry_wood)` in `arm_through` (closed).
  - `:5949`: `_optimize_with_dhw` entry build — seed only on coils, never shipped by descended coil arms (closed).

## Red checks

- `tests / fast (3.14, 4/4)` (at `546600ef30`, `1398182daa`, and `5e48864de8`): failed on two causes — (1) `tests/structure.py` (`+2` LOC: `16559 > 16557` / `21577 > 21575` at `546600ef30` and `16566 > 16564` / `21574 > 21572` at `5e48864de8`) because `ci: merge main` (`ledger_merge.py`) summed `#4296` and `#4154`'s shared 2-line unused-local deletion in `_optimize_space_only`; (2) `tests/features_plan.py` (`AttributeError` on `_off_breaches_hot_water` at lines `7034` and `7079` on `1398182daa` / `5e48864de8`) after `#4289` removed `_off_breaches_hot_water`. Process state: `merge-main` bot commits merge budgets by delta without re-measuring `structure.py` or running `features_plan.py`. Cheaper detectors: `PYTHONPATH=tests/hastub python3 tests/structure.py` (`~2s`) and `PYTHONPATH=tests/hastub python3 tests/features_plan.py` (already in `tests / fast`; standing cost zero); `review_packet.py` runs `structure_at_merge` at handoff. Countermeasure: compacted `_build_space_power_caps` wrapping (`-3` LOC), re-recorded `tests/structure_budgets.json` against `36117e2512`, and updated `_cr_off_id` / `_CR_DESC` in `tests/features_plan.py`.
- `pr-contract / pr-contract` (at `1398182daa` job `152102028851`): `carry_audit.py check` refused `Carry: R11-COLD-RANK-BOUND-REMEASURE` (`BAD-DEST`) after `#4289` closed `R11-COLD-RANK-BOUND-REMEASURE` (`resume.stage = done`). Cheaper detector: `python3 -I tools/audit/carry_audit.py check --body <file> --branch fix/r11-zero-power-builds-t3` (<1s, already run by `prepr.sh` and `body_push.sh`). Countermeasure: dismissed the closed carry below (`#4289` already merged).
- `tests / fast (3.14, 2/4)` (at `7ee7b17b5a` job `151852200937`): `tests/features_plan.py` failed `a descended arm absorbs a warm-start space re-descent shift within both P1 caps` (`1.1183 K / 0.005682 kW`); cleared in `546600ef30` (`151945269990`) and passes at `9a52161f5848` (`340/340`). Cheaper detector: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` (already in `tests / fast`).
- `tests / replay` (at `7ee7b17b5a` job `151852200924` and `1398182daa` job `152037116087`): `synthetic-dhw-only.json` hit transient GH runner CPU ceiling variance (`cpu_ratio 2.247` / `2.379` vs budget `2.084` / `2.022`); passed on `546600ef30` (`151945269983`). No cheaper local CPU-budget detector mirrors GH runner timing (per `tests/replay.py`).
- `tests / nightly-status` (at `7ee7b17b5a`, `546600ef30`, `1398182daa`, `5e48864de8`): main's nightly mutation status reporter; this diff touches none of its inputs.
- `gate`, `prelude`, `sweep-self`, `cancel-superseded` (on superseded/failing ancestors `592c9a2d81`, `7ee7b17b5a`, `546600ef30`, `1398182daa`): aggregate/cancellation checks reflecting the failures and supersessions above.

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json` (`R11-COLD-RANK-BOUND-REMEASURE`): `#4289` (`3a8d14d2e8`) already merged to `main`, removing `_off_breaches_hot_water` and `dhw_shortfall_k`; this branch absorbed `3a8d14d2e8` and adapted `tests/features_plan.py`. Carry: dismissed: #4289 already merged to main and adapted here
- `dev/programme/rosters/wave-r11-groups.json` (`R11-NIGHTLY-COLD-RANK`, zero-power-builds, roster carries 6 and 9): received and closed by this group; clamped non-coil pricing is covered by the clamped+priced-stops descended row. Carry: dismissed: received and closed by this group

## Friction

- `gate-scoping`: cost: `prepr.sh` ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` on macOS per `fixer.md` and `gate-scoping.md` (`derive_closures.sh` is Linux-only; GitHub Actions `closures-autofix` owns any closure update); full `replay.py --one tests/replay/install-away.json` ran >90m in `Stress and economics` under shared host contention and was stopped in favour of GH Actions `tests / replay` (passed at `546600ef30`, zero AST change in `optimizer.py` between `546600ef30` and `9a52161f5848` outside merged `#4293`/`#4289`/`#4290` and 3-line signature wrap). Carry: dismissed: scoped prepr and CI replay per gate-scoping.md and fixer.md

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
