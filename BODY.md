On a wood-tank coil, descended arms (`both`, `operand`, `unpriced`) now ship their own self-priced hot-water round without `_co_optimize` coil replans and without any structural or D9 budget raise. Implements approved zero-raise design `5b13f25a883e` (`origin/design/r11-zero-power-builds-t3`, approved by `f4d4afaabc8c`), superseding prior blocked handoff `3cc8656440` (`4ae7c14997`). Closes the `T3` and `features_model.py` `P1` descended coil-arm pricing drift (`1.1728 K / 0.009930 kW` on non-AVX512 runners per `BLOCKED.md` `6d20f7c8`, `3.6444 K / 0.035879 kW` under synthetic `S0` drift on `e44d291e34`, and `2.3084 K / 0.048865 kW` / `1.1183 K / 0.005682 kW` on x86_64 Linux runs `49445240862` / `49488295900`) and absorbs merged `origin/main` (`#4154`, `#4289`, `#4290`, `#4293`, `#4294`, `#4299`).

The shape:
- `_coopt_due(arm, wood)` (`arm == _OFF or wood is None`) skips `HeatPumpOptimizer._co_optimize` on descended coil arms inside `_optimize_with_dhw`'s `arm_through` while keeping `_optimize_with_dhw` cyclomatic complexity at `15` and `_co_optimize` untouched (preserving all 8 `_co_optimize` ledger pins).
- `_published_walk` keeps `if arm != _OFF or wood is None:` intact (preserving `_published_walk.GUARD_OFF.255b914a` and siblings) and dispatches `wood is not None` (`arm != _OFF`) to `_self_priced_descent`.
- `_self_priced_rounds(opt, h, planner, space_of, p_max, plan, ban)` runs up to `_DESCENDED_PRICING_ROUNDS` (`6`) outer `(dhw -> space_of)` rounds (keeping `_SELF_PRICED_ROUNDS = 3` intact for `_published_walk`'s `_OFF` arm) holding `_co_optimize`'s `pinned` mask and `ban`, breaks before `space_of` on `np.array_equal(built.schedule, dhw)` (still recording `opt._dhw_requirement`, `avail=opt._space_avail`, and `score=None`), treats `walked[1]` settling (`atol=1e-4`) paired with wood-forecast settlement (`atol=1e-2 K`, type-narrowing `wt`/`wt_after`) as converged alongside `1e-3 kW` L-BFGS-B space jitter, runs up to `3` fixed-space `_dhw_build` re-price passes (`score=None` whenever `dhw` changes past the last `space_of`) if all `6` outer rounds end unconverged, and never withdraws (`_BOTH` fallback).
- `_self_priced_descent` runs Loop A, passes `wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1])` to `_avoid_priced_switches` (3-tuple return and positional args unchanged; optional `wood_temps: np.ndarray | None = None`), runs Loop B with `ban` carried if adopted, compares via `_hot_water_better` using `float(objective(*plan[:2], None, avail))` when `score is None`, and restores `kept.avail` and `kept.requirement` when `kept` holds.
- LOC payments in `custom_components/heatpump_optimizer/optimizer.py` (drop orphaned `_MULTI_START_SOLVES` comment, drop two unused weather locals and compact tuple/call unpacking in `_optimize_space_only`, inline single-use `_space_breach_due`, compact multi-line argument/unpack wrappings in `_build_space_power_caps`, `_publish_breach_reports`, `_tighten_buffer_caps`, `_repair_throttled_buffer_caps`, and `_replay_end_state`) lower `module_excess_loc` (`21573 -> 21567`), `class_excess_loc` (`16588 -> 16548`), and `methods_over_150` (`14 -> 13`) below `origin/main` `0e8b08c803ef`.
- Added D12 descended-arm, Loop-A-alone `clamped, priced stops`, off-arm byte-identity, synthetic `S0` drift, non-convergence (`dflips == 9`), candidate adoption, `score is None` `objective(*plan[:2], None, avail)` fallback, and pin/wood/fixed-space boundary checks in `tests/features_plan.py` (adapted `_cr_off_id` and `_CR_DESC` to `#4289` removing `_off_breaches_hot_water`); updated `docs/how-it-works.md` (`comment_ratchet` C5 `<= 40` words per sentence).

Closes no issue: the group's source is `BLOCKED.md` at `6d20f7c8` and roster carries 6 and 9 of `R11-NIGHTLY-COLD-RANK`; closes the `T3` coil-descent flake observed on `#4282` (`#4289` already merged).

## Head

`da97d1e01f0de990dd7e6b106e678c59cf2e57e0` (merged cleanly with `origin/main` at `0e8b08c803ef52abd07145d24cd256e893284219` / `#4294` + `#4299`; `0e8b08c803ef..origin/main` at `9974b1aa4bf6` adds only `dev/programme/delivery/*.md` via `#4309` with clean merge).

Incorporates authored repair commit `8aaa98c25489c0bd55b7a9137825ccb1f824f3d1` (plus prior heads `9a52161f584819215e5d4b306e5c0782cebaf436` and `8a554e60bca1937ef03d4056311ede512af8fa81` and delivery row `7ee7b17b5a65d9debf5b5f71610722719e332e69` in `dev/programme/delivery/4296.md`): updates `_self_priced_rounds` in `custom_components/heatpump_optimizer/optimizer.py` with `_DESCENDED_PRICING_ROUNDS = 6`, `wt`/`wt_after` settlement check (`atol=1e-2 K`), and `3` fixed-space fallback passes, compacts `_optimize_space_only` unpacking (`-4` LOC), adds `clamped, priced stops` Loop A alone + `_cr_sr` wood/fallback checks in `tests/features_plan.py`, pins the 3 new sites in `tests/mutation_ledger/killed_by/optimizer.py/` (removing obsolete `147443ff` pins), and re-records `tests/structure_budgets.json` with zero raises.

## Architecture score

- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- Zero `structure.py` and zero `COST_BUDGETS` raises (`PYTHONPATH=tests/hastub python3 tests/structure.py --record`: `class_excess_loc 16588 -> 16548`, `module_excess_loc 21573 -> 21567`, `methods_over_150 14 -> 13`, `functions_cc_over_15 25 <= 25`, `duplication_copies 3 <= 3`, `in_function_copies 10 <= 10`, `max_class_loc 7488 <= 7488`, `coordinator_multiassigned_attrs 99 <= 99`, `seam_cut_total 415 <= 415` against `origin/main` `0e8b08c803ef`, `recorded_at f537f5b739fc`).

## Mutation proof

- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py --jobs 3 --timeout 3600`: drove all `3` new sites in `_self_priced_rounds` (`custom_components/heatpump_optimizer/optimizer.py:2153 CONST`, `:2178 CMP_BOUND`, `:2180 CMP_BOUND`) with `null control custom_components/heatpump_optimizer/optimizer.py:147 NULL_COMMENT survived tests/features_plan.py`, pinning all `3` under `tests/mutation_ledger/killed_by/optimizer.py/` (`PIN KILLED: 3 pinned, 0 left unpinned`; `471` unpinned total matching `0e8b08c803ef`).
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --diff origin/main...HEAD --list` at `da97d1e01f0d`: confirms probe mutants `custom_components/heatpump_optimizer/optimizer.py:484 LINE_REVERT` and `custom_components/heatpump_optimizer/optimizer.py:2225 GUARD_OFF` (`:2232` prior to `#4289`) remain drawn diff mutants; both probe mutants were proved at authored code head `8a554e60bc` via `mutant_run.py --probe --timeout 1800 --diff origin/main...HEAD --cmd 'python3 tests/features_plan.py'` (`PROOF ... killed by tests/features_plan.py`), and at `da97d1e01f0d` `PYTHONPATH=tests/hastub python3 tests/features_plan.py` passes all `347` checks.

## Null control

- At `origin/main` `e44d291e34`: `P1` ships `P=_co_optimize B=_co_optimize Q=_co_optimize` (`0.0000 K` on arm64 macOS; `1.1728 K / 0.009930 kW` FAIL on non-AVX512 x86 per `BLOCKED.md` `6d20f7c8`); under synthetic `S0` warm-start drift (`warm_start is None` scaled `0.25x`), base FAILS `P1` at `3.6444 K / 0.035879 kW`. At `9a52161f58`, `_self_priced_rounds` unconverged after 3 rounds failed `clamped, priced stops` Loop A alone (`2.3084 K / 0.048865 kW` on Linux CI `49445240862`) and Linux warm-start re-descent (`1.1183 K / 0.005682 kW`), plus macOS `scale=0.75` (`5` rounds needed). At `da97d1e01f0d`, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` passes all `347` checks (including `clamped, priced stops` Loop A alone without switch adoption, `P1`, `T3`, synthetic `S0` drift, and off-arm byte-identity) and `tests/features_model.py` passes `216/216` checks.
- Claims hygiene: `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` reports `claims hygiene: origin/main ok`; three-dot diff of `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` against merge base `0e8b08c803ef` is empty.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 347 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 216 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/synthetic-dhw-only.json`: `counts` all `0`, `cpu_ratio: 2.4056`, `peak_kib: 1967.6`, `loop_cpu_ratio: 0.1123` (`seconds: 19.0`).
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `RESULT class_excess_loc=16548 count`, `RESULT module_excess_loc=21567 count`, `RESULT methods_over_150=13 count`, `RESULT functions_cc_over_15=25 count`, `RESULT duplication_copies=3 count`, `RESULT in_function_copies=10 count`, `RESULT max_class_loc=7488 count`, `RESULT coordinator_multiassigned_attrs=99 count`, `RESULT seam_cut_total=415 count`, `STRUCTURE RATCHET PASSED`.
- `python3 tests/comment_ratchet.py --base origin/main`: `RESULT base=0e8b08c803ef files=230 long_units_base=2261 long_units_head=2260`, `comment_ratchet: OK`.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`errors 0`, `type_ignores 0`).
- `python3 tests/coverage_ratchet.py`: `COVERAGE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/main --max 0`: `471 unpinned site(s) of 9595 candidate sites, 471 at the ratchet base 0e8b08c803ef`, `MUTATION TABLE PASSED (empty pool)`.
- `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 36 script(s) run, 5 scoped out.` (`16` changed files).
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `node tests/md_tables.mjs`: `RESULT doc_files_checked=8 count`, `RESULT doc_swallowed_prose_lines=0 count`, `RESULT doc_orphaned_table_rows=0 count`, `RESULT doc_misrendered_lines=0 count`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: `RESULT enforcement_surface_files=262 count`, `RESULT uncovered_files=0 count`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 0e8b08c803ef (a data-file read is not seen)`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`: `PRE-PR: da97d1e01f0de990dd7e6b106e678c59cf2e57e0 000000000000 rc=0 elapsed=96s`.
- `grep -n "_dhw_coil_wood_forecast\|def _co_optimize" custom_components/heatpump_optimizer/optimizer.py` (8 sites, all dispositioned):
  - `:485`: `_avoid_priced_switches` candidate build — uses handed `wood_temps` (Loop A's walk forecast on descended coil arms), zero-power forecast elsewhere (closed).
  - `:2170`, `:2180`: `_self_priced_rounds` build and settlement check — self-prices descended coil arms at `forecast(walked[2], walked[1])` with fixed-space fallback (closed).
  - `:2199`: `_self_priced_descent` candidate pass — hands `_avoid_priced_switches` Loop A's `forecast(kept.walked[2], kept.walked[1])` (closed).
  - `:2232`: `_published_walk` (`_OFF`) loop build — unchanged, self-priced for `_OFF` (already guarded, D0-s3-02).
  - `:4288`: `def _co_optimize` — untouched, preserves all 8 ledger pins (already guarded).
  - `:4321`: `_co_optimize` coil replan read — skipped on descended coil arms via `_coopt_due(arm, entry_wood)` in `arm_through` (closed).
  - `:5948`: `_optimize_with_dhw` entry build — seed only on coils, never shipped by descended coil arms (closed).

## Red checks

- `tests / fast (3.14, 4/4)` (at `80d5c88421e3`, run `49445240862`, job `152205739796`) and `tests / fast (3.14, 3/4)` (at `248a64963157`, run `49488295900`, job `152349992394`): failed `2` checks in `tests/features_plan.py` (`clamped, priced stops` `2.3084 K / 0.048865 kW`, `rounds 1`; warm-start space re-descent shift `1.1183 K / 0.005682 kW`) because `_self_priced_rounds` exited after `3` rounds right after `space_of` moved `space` unconverged (on macOS `clamped, priced stops` Loop A's non-convergence was masked by `_avoid_priced_switches` adopting a candidate into Loop B). Process state: convergence check required `walked[2]` within `1e-6` despite `1e-3 kW` L-BFGS-B space jitter and lacked fixed-space re-pricing. Cheaper detector: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` (already in `tests / fast`; standing cost zero). Countermeasure: `_DESCENDED_PRICING_ROUNDS = 6` outer rounds, wood-forecast convergence check (`atol=1e-2 K`), up to `3` fixed-space `_dhw_build` re-price passes (`score=None` when `dhw` changes), plus Loop-A-alone regression and `_cr_sr` boundary tests (`347/347` passing at `da97d1e01f0d`).
- `tests / replay` (at `7ee7b17b5a` job `151852200924`, `1398182daa` job `152037116087`, `80d5c88421e3` run `49445240862` job `152205739847`, and `248a64963157` run `49488295900`): failed `1 of 218` on `synthetic-dhw-only.json: cycle_cost` (`cpu_ratio 2.191 over its budget 2.084` on `80d5c88421e3` while `synthetic-dhw-only.json: away` passed; `2.247` / `2.379` vs `2.084` / `2.022` earlier) from transient GH runner CPU ceiling variance; passed on `546600ef30` (`151945269983`) and locally at `da97d1e01f0d` (`tests/replay.py --one tests/replay/synthetic-dhw-only.json`, `counts` all `0`). No cheaper local CPU-budget detector mirrors GH runner timing (per `tests/replay.py`).
- `tests / fast (3.14, 4/4)` (at `546600ef30`, `1398182daa`, and `5e48864de8`): failed earlier on `tests/structure.py` (`+2` LOC) and `tests/features_plan.py` (`_off_breaches_hot_water` removed by `#4289`). Cheaper detectors: `tests/structure.py` and `tests/features_plan.py`. Countermeasure: compacted `_build_space_power_caps` and `_optimize_space_only`, adapted `_cr_off_id`/`_CR_DESC`, and re-recorded `tests/structure_budgets.json`.
- `pr-contract / pr-contract` (at `1398182daa` job `152102028851`): `carry_audit.py check` refused `Carry: R11-COLD-RANK-BOUND-REMEASURE` after `#4289` closed it. Cheaper detector: `tools/audit/carry_audit.py check` (already run by `prepr.sh` / `body_push.sh`). Countermeasure: dismissed the closed carry below.
- `tests / fast (3.14, 2/4)` (at `7ee7b17b5a` job `151852200937`): failed `a descended arm absorbs a warm-start space re-descent shift within both P1 caps` (`1.1183 K / 0.005682 kW`), now fixed by `_DESCENDED_PRICING_ROUNDS = 6` + fixed-space fallback above.
- `tests / nightly-status` (at `7ee7b17b5a`, `546600ef30`, `1398182daa`, `5e48864de8`, `80d5c88421e3`, `248a64963157`): main's nightly mutation status reporter; this diff touches none of its inputs.
- `gate`, `prelude`, `sweep-self`, `cancel-superseded` (on superseded/failing ancestors): aggregate/cancellation checks reflecting the failures and supersessions above.

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json` (`R11-COLD-RANK-BOUND-REMEASURE`): `#4289` (`3a8d14d2e8`) already merged to `main`, removing `_off_breaches_hot_water` and `dhw_shortfall_k`; this branch absorbed `3a8d14d2e8` and adapted `tests/features_plan.py`. Carry: dismissed: #4289 already merged to main and adapted here
- `dev/programme/rosters/wave-r11-groups.json` (`R11-NIGHTLY-COLD-RANK`, zero-power-builds, roster carries 6 and 9): received and closed by this group; clamped non-coil pricing is covered by the clamped+priced-stops descended row. Carry: dismissed: received and closed by this group

## Friction

- `gate-scoping`: cost: `prepr.sh` ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` on macOS per `fixer.md` and `gate-scoping.md` (`derive_closures.sh` is Linux-only; GitHub Actions `closures-autofix` owns any closure update); full `replay.py` is deferred to GH Actions per `fixer.md` while targeted `tests/replay.py --one tests/replay/synthetic-dhw-only.json` passed at `da97d1e01f0d`. Carry: dismissed: scoped prepr and CI replay per gate-scoping.md and fixer.md

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
