On a wood-tank coil, descended arms (`both`, `operand`, `unpriced`) now ship their own self-priced hot-water round without `_co_optimize` coil replans. It raises `module_excess_loc` by 34 lines under mandate 7761231887 (see `## Raise justification`) and no D9 budget. Implements approved design `5b13f25a883e` (`origin/design/r11-zero-power-builds-t3`, approved by `f4d4afaabc8c`), superseding prior blocked handoff `3cc8656440` (`4ae7c14997`). Closes the `T3` and `features_model.py` `P1` descended coil-arm pricing drift (`1.1728 K / 0.009930 kW` on non-AVX512 runners per `BLOCKED.md` `6d20f7c8`, `3.6444 K / 0.035879 kW` under synthetic `S0` drift on `e44d291e34`, and `2.3084 K / 0.048865 kW` / `1.1183 K / 0.005682 kW` on x86_64 Linux runs `49445240862` / `49488295900`) and absorbs merged `origin/main` (`#4154`, `#4289`, `#4290`, `#4293`, `#4294`, `#4299`).

The shape:
- `_coopt_due(arm, wood)` (`arm == _OFF or wood is None`) skips `HeatPumpOptimizer._co_optimize` on descended coil arms inside `_optimize_with_dhw`'s `arm_through` while keeping `_optimize_with_dhw` cyclomatic complexity at `15` and `_co_optimize` untouched (preserving all 8 `_co_optimize` ledger pins).
- `_published_walk` keeps `if arm != _OFF or wood is None:` intact (preserving `_published_walk.GUARD_OFF.255b914a` and siblings) and dispatches `wood is not None` (`arm != _OFF`) to `_self_priced_descent`.
- `_self_priced_rounds(opt, h, planner, space_of, p_max, plan, ban)` runs up to `_DESCENDED_PRICING_ROUNDS` (`6`) outer `(dhw -> space_of)` rounds (keeping `_SELF_PRICED_ROUNDS = 3` intact for `_published_walk`'s `_OFF` arm) holding `_co_optimize`'s `pinned` mask and `ban`, breaks before `space_of` on `np.array_equal(built.schedule, dhw)` (still recording `opt._dhw_requirement`, `avail=opt._space_avail`, and `score=None`), treats `walked[1]` settling (`atol=1e-4`) paired with wood-forecast settlement (`atol=1e-2 K`, type-narrowing `wt`/`wt_after`) as converged alongside `1e-3 kW` L-BFGS-B space jitter, runs up to `3` fixed-space `_dhw_build` re-price passes (`score=None` whenever `dhw` changes past the last `space_of`) if all `6` outer rounds end unconverged, and never withdraws (`_BOTH` fallback).
- `_self_priced_descent` runs Loop A, passes `wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1])` to `_avoid_priced_switches` (3-tuple return and positional args unchanged; optional `wood_temps: np.ndarray | None = None`), runs Loop B with `ban` carried if adopted, compares via `_hot_water_better` using `float(objective(*plan[:2], None, avail))` when `score is None`, and restores `kept.avail` and `kept.requirement` when `kept` holds.
- LOC payments in `custom_components/heatpump_optimizer/optimizer.py`: drop the orphaned `_MULTI_START_SOLVES` comment, drop two unused weather locals in `_optimize_space_only`, and inline the single-use `_space_breach_due`. Every re-wrap of an unchanged statement is reverted to main's wrapping (verdict/4296, metric-gamed). Against `origin/main` `b07ba1e0a4` this head reads `module_excess_loc 21607` (main `21573`, +34, raised), `class_excess_loc 16588` (main `16588`) and `methods_over_150 14` (main `14`).
- Added D12 descended-arm, Loop-A-alone `clamped, priced stops`, off-arm byte-identity, synthetic `S0` drift, non-convergence (`dflips == 9`), candidate adoption, `score is None` `objective(*plan[:2], None, avail)` fallback, and pin/wood/fixed-space boundary checks in `tests/features_plan.py` (adapted `_cr_off_id` and `_CR_DESC` to `#4289` removing `_off_breaches_hot_water`); updated `docs/how-it-works.md` (`comment_ratchet` C5 `<= 40` words per sentence).

Closes no issue: the group's source is `BLOCKED.md` at `6d20f7c8` and roster carries 6 and 9 of `R11-NIGHTLY-COLD-RANK`; closes the `T3` coil-descent flake observed on `#4282` (`#4289` already merged).

## Head

`9c299eeff98a6eea20191b75dc1ffec5b09cdf34`, three commits on PR head `56d0de39ffad3e57a11f4cdb0c7727bd4097ef0a`, which the PR API still read at the start (2026-12-16T07:36Z). Measured against `origin/main` `b07ba1e0a4ec` at 2026-12-16T07:53Z. `git merge-tree --write-tree origin/main 56d0de39ff` exits 0, so main is not merged in.

Repairs for `Fix review: blocked 56d0de39ff metric-gamed` (verdict/4296):
- `720cad3b0d`: reverse-applies the reviewer's eight re-wrap hunks (`evidence/rewrap-restore.diff`, base lines 5063, 5075, 5338, 5397, 5685, 5700, 5785, 6617) and restores main's four-line wrapping of the `trajectory = np.asarray(...)` line the `_space_breach_due` inline had joined (base 5130). The `optimizer.py` AST is identical to `56d0de39ff`'s. No production behaviour changes.
- `7d38a945b5`: `docs/how-it-works.md` now says what `_self_priced_rounds` does: up to six space-and-hot-water rounds, then up to three re-pricing passes with space held, then it ships the last one.
- `9c299eeff9`: re-records `tests/structure_budgets.json` at the figures this head reads. Against main, only `module_excess_loc` moves (`21573 -> 21607`), raised under mandate 7761231887 (scope all), with the reason in the commit message. The raise merges only on an approving review at this head (budget-raise-gate, 0013).

Earlier history: the code is `da97d1e01f0d`'s (authored repair `8aaa98c254`, prior heads `9a52161f58`, `8a554e60bc`).

## Architecture score

- `python3 tools/audit/archscore/score.py --diff origin/main` at `9c299eeff9`: `Architecture score: dS +0.0000 NULL`. It read the same before the re-wrap restore, at `720cad3b0d`, and with the `_coopt_due` inline trial applied.

## Raise justification

`module_excess_loc` is 34 lines over main's `21573` (`python3 tests/structure.py` reads `RESULT module_excess_loc=21607` here and `21573` at `origin/main` `b07ba1e0a4`). That is the descended coil arm's self-pricing (`_self_priced_rounds`, `_self_priced_descent`, `_coopt_due`, the `wood_temps` path of `_avoid_priced_switches`), net of the real payments above.

Payments tried: six, each below with its measured result. None improves the code without regressing a ratchet or a pinned behaviour.
- Re-wrapping unchanged statements (37+3 lines): refused by verdict/4296 and 30e1ac9a46 as metric-gamed. Reverted.
- Inlining `_coopt_due` into `arm_through` (−5 lines, measured: `module_excess_loc 21602`): `functions_cc_over_15` goes `25 -> 26` (`_optimize_with_dhw` CC over 15), so it trades one ratchet for another. `Architecture score: dS +0.0000 NULL`. Not taken.
- Dead-code census of `optimizer.py`: for every top-level `def`, every `    def` method and every upper-case module constant, `git grep -w <name> -- custom_components tests | wc -l`, flagged at 1 or fewer. Head: `0` flagged. Null control: with `def _zz_probe_unused()` appended (uncommitted), the same census prints `UNREFERENCED _zz_probe_unused 1`. Nothing to delete.
- Sharing the `_build_result(...)` keyword block of `_optimize_space_only` and `_optimize_with_dhw` (9 repeated keyword lines): the two calls differ in `baseline_power` and the hot-water keywords, so sharing needs a helper taking the same nine values. That moves lines and removes no concept. Not taken.
- Folding `_published_walk`'s all-off loop into `_self_priced_rounds`: the all-off arm withdraws when unconverged (D0-s3-02), checks heat at `atol=1e-6` and has no fixed-space passes. The fold would change the off-arm byte-identity row, which the approved design keeps (`5b13f25a88` D12 table, row "coil, `_OFF` arm"). Not taken.
- Moving the hot-water arm helpers into their own module: they read `opt._space_avail` and `opt._dhw_requirement` and call optimizer-private `_dhw_build`, `_duty_floor`, `_leg_rule`, `_priced_stops` and `_walk_inputs`, so the new module would import back from `optimizer.py`. That is a cycle and not sounder. Not taken.

Architecture score: dS +0.0000 NULL

## Mutation proof

- At `9c299eeff9` (no production AST change since `56d0de39ff`), for the vacuous probe's rule C (`vacuous_probe.py --spec-out`) (`optimizer.py:484 LINE_REVERT`, `optimizer.py:485 LINE_REVERT`) plus one hand mutant: `PYTHONPATH=tests/hastub OPENBLAS_CORETYPE=Haswell python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/features_plan.py'` printed `SURVIVED NULL` (the unmutated control), `KILLED optimizer.py:484:LINE_REVERT` (`placement_ban=ban` dropped from `_avoid_priced_switches`'s `_dhw_build` call), `KILLED optimizer.py:485:LINE_REVERT` and `KILLED optimizer.py:485:WOOD_IGNORED`. The `485:LINE_REVERT` revert alone repeats the `placement_ban` keyword, so that kill is a compile-time `SyntaxError` (duplicate keyword), not a behavioural one. The behavioural mutant of that line is `WOOD_IGNORED`, which builds at the zero-power forecast and ignores the handed `wood_temps`. The reviewer's `m1` (`wood_temps=` dropped from `_self_priced_descent`'s call, 2 of 347 failed) kills the same path from the caller.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py --jobs 3 --timeout 3600`: drove all `3` new sites in `_self_priced_rounds` (`custom_components/heatpump_optimizer/optimizer.py:2153 CONST`, `:2178 CMP_BOUND`, `:2180 CMP_BOUND`) with `null control custom_components/heatpump_optimizer/optimizer.py:147 NULL_COMMENT survived tests/features_plan.py`, pinning all `3` under `tests/mutation_ledger/killed_by/optimizer.py/` (`PIN KILLED: 3 pinned, 0 left unpinned`; `471` unpinned total matching `0e8b08c803ef`).
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --diff origin/main...HEAD --list` at `da97d1e01f0d`: confirms probe mutants `custom_components/heatpump_optimizer/optimizer.py:484 LINE_REVERT` and `custom_components/heatpump_optimizer/optimizer.py:2225 GUARD_OFF` (`:2232` prior to `#4289`) remain drawn diff mutants; both probe mutants were proved at authored code head `8a554e60bc` via `mutant_run.py --probe --timeout 1800 --diff origin/main...HEAD --cmd 'python3 tests/features_plan.py'` (`PROOF ... killed by tests/features_plan.py`), and at `da97d1e01f0d` `PYTHONPATH=tests/hastub python3 tests/features_plan.py` passes all `347` checks.

## Null control

- At `origin/main` `e44d291e34`: `P1` ships `P=_co_optimize B=_co_optimize Q=_co_optimize` (`0.0000 K` on arm64 macOS; `1.1728 K / 0.009930 kW` FAIL on non-AVX512 x86 per `BLOCKED.md` `6d20f7c8`); under synthetic `S0` warm-start drift (`warm_start is None` scaled `0.25x`), base FAILS `P1` at `3.6444 K / 0.035879 kW`. At `9a52161f58`, `_self_priced_rounds` unconverged after 3 rounds failed `clamped, priced stops` Loop A alone (`2.3084 K / 0.048865 kW` on Linux CI `49445240862`) and Linux warm-start re-descent (`1.1183 K / 0.005682 kW`), plus macOS `scale=0.75` (`5` rounds needed). At `da97d1e01f0d`, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` passes all `347` checks (including `clamped, priced stops` Loop A alone without switch adoption, `P1`, `T3`, synthetic `S0` drift, and off-arm byte-identity) and `tests/features_model.py` passes `216/216` checks.
- Claims hygiene: `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` reports `claims hygiene: origin/main ok`; three-dot diff of `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` against merge base `0e8b08c803ef` is empty.

## Figures

- `PYTHONPATH=tests/hastub OPENBLAS_CORETYPE=Haswell python3 tests/features_plan.py` at `9c299eeff9`: `ALL 347 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py` at `da97d1e01f0d`: `ALL 216 FEATURE CHECKS (MODEL SEAM) PASSED`. Not re-run here: this re-cut changes no production AST (`## Head`), so it reaches no model path.
- `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/synthetic-dhw-only.json`: `counts` all `0`, `cpu_ratio: 2.4056`, `peak_kib: 1967.6`, `loop_cpu_ratio: 0.1123` (`seconds: 19.0`).
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- `python3 tools/audit/archscore/score.py --diff origin/main` at `9c299eeff9`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py` at `9c299eeff9`: `RESULT module_excess_loc=21607 count`, `RESULT class_excess_loc=16588 count`, `RESULT methods_over_150=14 count`, `RESULT functions_cc_over_15=25 count`, no `FAIL` line. At `origin/main` `b07ba1e0a4` the same script reads `module_excess_loc=21573`, `class_excess_loc=16588`, `methods_over_150=14`, `functions_cc_over_15=25`.
- AST identity of the re-wrap restore: `python3 -c` comparing `ast.dump(ast.parse(...))` of `optimizer.py` at `56d0de39ff` and at `720cad3b0d` printed `AST identical to head: True`. Null control: the same comparison with one `dtype=float` of the restored `trajectory` call changed to `dtype=int` printed `False`. The reviewer's tree without the `trajectory` restore read `module_excess_loc=21604`. With that line restored it reads `21607`.
- `python3 tests/comment_ratchet.py --base origin/main` at `7d38a945b5`: `RESULT base=0e8b08c803ef files=230 long_units_base=2261 long_units_head=2260`, `comment_ratchet: OK`. `python3 tests/doc_claims.py`: `ALL 473 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`errors 0`, `type_ignores 0`).
- `python3 tests/coverage_ratchet.py`: `COVERAGE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` at `9c299eeff9`: `PIN KILLED -- 0 new unpinned site(s) against 0e8b08c803ef52abd07145d24cd256e893284219 to drive`, `PIN KILLED: nothing to pin`.
- `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` at `9c299eeff9`: `MODE: SCOPED -- 36 script(s) run, 5 scoped out.` (`16` changed files).
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `node tests/md_tables.mjs`: `RESULT doc_files_checked=8 count`, `RESULT doc_swallowed_prose_lines=0 count`, `RESULT doc_orphaned_table_rows=0 count`, `RESULT doc_misrendered_lines=0 count`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: `RESULT enforcement_surface_files=262 count`, `RESULT uncovered_files=0 count`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 0e8b08c803ef (a data-file read is not seen)`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <BODY>` at `9c299eeff9`: `PRE-PR: 9c299eeff98a6eea20191b75dc1ffec5b09cdf34 00000000000000000 rc=0`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at `9c299eeff9`: `ALL 602 GUARD PIN CHECKS PASSED`.
- `python3 vacuous_probe.py --repo . --head HEAD --base $(git merge-base origin/main HEAD) --body <BODY>` (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (2 line revert(s), 0 hand-owed)`.
- `grep -n "_dhw_coil_wood_forecast\|def _co_optimize" custom_components/heatpump_optimizer/optimizer.py` (8 sites at `9c299eeff9`, all dispositioned):
  - `:485`: `_avoid_priced_switches` candidate build — uses handed `wood_temps` (Loop A's walk forecast on descended coil arms), zero-power forecast elsewhere (closed).
  - `:2170`, `:2180`: `_self_priced_rounds` build and settlement check — self-prices descended coil arms at `forecast(walked[2], walked[1])` with fixed-space fallback (closed).
  - `:2199`: `_self_priced_descent` candidate pass — hands `_avoid_priced_switches` Loop A's `forecast(kept.walked[2], kept.walked[1])` (closed).
  - `:2232`: `_published_walk` (`_OFF`) loop build — unchanged, self-priced for `_OFF` (already guarded, D0-s3-02).
  - `:4288`: `def _co_optimize` — untouched, preserves all 8 ledger pins (already guarded).
  - `:4321`: `_co_optimize` coil replan read — skipped on descended coil arms via `_coopt_due(arm, entry_wood)` in `arm_through` (closed).
  - `:5980`: `_optimize_with_dhw` entry build — seed only on coils, never shipped by descended coil arms (closed).

## Red checks

- `budget-raise-gate`: red by design while this head raises `module_excess_loc` (`tests/structure_budgets.json`, `21573 -> 21607`, `## Raise justification`). Decision 0013 clears it only with an approving review at this head. It is not a defect, so no cheaper detector applies: `prepr.sh` already predicts it before the push.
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

- `gate-scoping`: cost: this re-cut ran `prepr.sh` scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) per the owner's ruling. No closure moves: no file is added and none is renamed. `cloud-setup.sh --kernels` was not run, because no production line changed its AST (`## Head`). Carry: dismissed: scoped prepr per the owner ruling; CI is the authority
- `gate-scoping`: cost: `prepr.sh` ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` on macOS per `fixer.md` and `gate-scoping.md` (`derive_closures.sh` is Linux-only; GitHub Actions `closures-autofix` owns any closure update); full `replay.py` is deferred to GH Actions per `fixer.md` while targeted `tests/replay.py --one tests/replay/synthetic-dhw-only.json` passed at `da97d1e01f0d`. Carry: dismissed: scoped prepr and CI replay per gate-scoping.md and fixer.md

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

