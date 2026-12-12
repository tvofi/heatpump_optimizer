R11-D12-clamped-caps (D12 survey pass 3, gap P3-G3 at 66fcb7282b64), built to the approved design `design/r11-d12-clamped-caps` b14475995a9b426ce908e9535a9007990b3fdd11 (`design-verdict/r11-d12-clamped-caps`: "Design review: approve b14475995a"). Before this change, on a clamped (on/off) install a per-step cap under `min_electrical_power` was overridden by the projection, which raised every running step to p_min, so the plan ran over the cap (silent window, fuse guard or capacity envelope) and reported `power_cap_breach_c` 0.0. Ruling (design): the ceiling wins. Such a step is off for both channels, and the cost is reported through `power_cap_breach_c`.

What moves (owner `optimizer.py`, predicate in `runs.py`; no other production file):
- `runs.off_under_floor(off, caps, floor)`: a leaf beside `floor_kw`. It returns the Off mask widened by `caps < floor - 1e-9`. When there is no floor, no cap or no step under the floor, it returns its own argument, the same object.
- Call 1, `HeatPumpOptimizer.optimize`: `off_steps` passes through the predicate with `power_caps_extra` and `_duty_floor(self)`, which is None unless `clamp_planned_levels`. Every reader of `off_steps` then applies at those steps: `_build_space_power_caps` zeroes space there, and `_dhw_build` forces DHW off and re-buys it outside them.
- Call 2, `_tighten_buffer_caps`: a throttled-buffer repaired cap under the floor becomes 0.0. This is the same predicate on a one-element list. The repair runs after call 1 has read the caps.
- Reason codes: both classifiers read `_idle_caps(h.power_caps_extra, _duty_floor(self))`, so a sub-floor cap reads 0 and the step publishes `idle_fuse`. `_dhw_reason_list` takes the caps as an argument instead of reading `h.power_caps_extra`.
- Unchanged: `_onto_band`, `_stage_box`, `_projection` and `_realize_joint`. Once no positive cap sits under p_min, raising a step to p_min stays under every cap.
- Ratchet payment, in `_build_space_power_caps` (inside the class): one nameplate ceiling build in place of two, and `np.pad` in place of a hand-built `np.concatenate` for a short external-cap series. Both are behaviour-preserving: the goldens report no drift, and the cap tests at `tests/features.py`'s "#3 the external cap holds through DHW blocks" pass.
- Docs, `docs/configuration.md`: the capacity-envelope row, the fuse-guard row and the silent-mode row each state the on/off case: the pump stays off at those steps and the shortfall is reported.

Consequences the design states (a)-(d), each pinned below: a DHW force-on pin at a sub-floor cap step is zeroed (F1); the anti-legionella cycle is not placed when every step is capped (L1); the pin-safety loop never re-buys those steps; and hot water is re-bought outside a partial window (P1).

Alternatives (design): the floor-wins ruling lost, because it needs the cap's source as a new `SolveLimits` field, so two owners. Editing `_onto_band`/`_stage_box` to read caps also lost: it is three sites and a parallel mechanism, where the Off door already exists and all of its readers apply.

### D12 combination matrix

Axes (the design's Matrix A and B). The change is reached through `levels_clamped` (on_off / auto without frequency → clamped; modulating → not clamped), p_min against the cap, and the cap's source. The axes buffer, valve, zones, secondary heat, optional sensors, emitters, combi, legionella, DHW pins and window extent each change what the solve does at a capped step. The optimizer-level tests solve the golden house (`golden.make`, fixed start, no wall clock) at p_min 3.0, p_max 3.5 and cap 2.1 kW unless the row says otherwise. They are in `tests/features_plan.py` under `# --- R11-D12-clamped-caps` (the design named `tests/features.py`, which is frozen: `features_freeze.py` homes this span, whose modules are `optimizer`, `runs` and `silent_mode`, in the plan seam). The coordinator-level probe `axes_probe.py` (the design's Appendix) runs the same rows through `_async_update_data`. Its figures are wall-clock dependent: base | head below, taken minutes apart.

| row | axes | test (`tests/features_plan.py`) | base | head |
|---|---|---|---|---|
| C0 | clamped, DHW, no buffer, all-day cap | "clamped caps C0 (control …)", "C0: … plans no hot water at all" | over 82, breach 0.0, DHW 14.25 kWh | over 0, breach > 0, DHW 0 |
| C0n | C0 without DHW | "clamped caps C0 without DHW" | over 67 | over 0 |
| src-silent | cap from `silent_mode.caps` (fraction 0.6) | "silent-sourced" | over 82 | over 0 |
| src-fuse | cap from `EntryConfig.fuse_kw()` (9.13 A, 1 phase, 2.10 kW) | "fuse-sourced" | over 82 | over 0 |
| src-env | cap from `HeatPumpOptimizerCoordinator._capacity_caps` on its floor | "envelope-sourced" | over 82 | over 0 |
| M | modulating (clamp off), p_min 3.0 | "a modulating pump keeps running at the capped steps (null row)" | ok | ok |
| P-low | clamped, p_min 1.2 under the cap | "a clamped pump whose floor is under the cap keeps running at it (null row)" | ok | ok |
| V1 | mixing valve `smart_write` | "V1 (mixing valve throttling)" | over 81 | over 0 |
| V2 | valve + 200 L buffer | "V2" | over 77 | over 0 |
| B1 | 200 L buffer, no valve | "B1" | over 82 | over 0 |
| V3 | valve + 50 L buffer at 44.5 °C (max 45), winter_mild, **no cap** (call 2) | "V3: a repaired buffer cap is 0 or at least p_min …", "V3: the row reaches the repair's zeroing" | 19 sub-floor repaired caps, 19 steps over them | 0, 0 |
| V4 | V3 at p_min 1.2 | "V4: … zeroes no cap (null row)" | ok | ok |
| Z1 | two zones | "Z1" | over 96 | over 0 |
| X1 | secondary heat, 1 kW `external_heat_kw` | "X1" | over 56 | over 0 |
| S1 | humidity series present (the optional-sensor input the optimizer reads) | "S1" | over 82 | over 0 |
| E1 | floor/floor emitters, concrete-slab preset | "E1" | over 82 | over 0 |
| K1 | combi DHW store | "K1" | over 82 | over 0 |
| L1 / L0 | anti-legionella due (160 h of 168), all-day cap / no cap | "L1: no anti-legionella cycle is placed … L0 places it uncapped" | L1 hour 1.0, over 81 | L1 hour None, over 0; L0 placed at both |
| F1 / F0 | DHW force-on pin at steps 40-43, cap 2.1 there / cap = p_min there | "F1: a DHW force-on pin at a sub-floor cap step ships no hot water …; at p_min it runs" | F1 over 16, breach 0.0 | F1 0 kWh at the pin, breach reported; F0 runs |
| P1 | partial window (first 32 steps) | "P1: … hot water only outside it, … no tank-floor breach" | over 28, DHW 15 kWh in the window | over 0, DHW only outside, `dhw_floor_breach_c` None |
| P2 | P1 without DHW | "P2" | over 28 | over 0 |
| R | reason codes on C0 | "a step capped under p_min publishes idle_fuse on both channels" | space/DHW reasons without `idle_fuse` | all `idle_fuse` |

Unreachable, with the reason in code: **cooling**. The optimizer plans heating power only, and `no_cooling_circuit` is read by `supply_hold.py` alone, after the plan. **Control surface**: it reaches the change only through `levels_clamped` (rows M and C0). The heat-curve and set-point surfaces write after the plan. Optional sensors other than humidity (supply, return, house power) do not reach `optimize`'s caps or Off mask. Coordinator row S1 below measures them present.

Coordinator level (`axes_probe.py`, silent 0.6 all-day unless stated; `over` / `breach_c` / extra):

| row | base | head |
|---|---|---|
| C0 | 65 / 0.0 / DHW 6.75 kWh | 0 / 3.709 / DHW 0 |
| V1 | 65 / 0.0 / over-repair 56 | 0 / 3.655 / over-repair 0 |
| V2 | 60 / 0.0 / over-repair 51 | 0 / 3.43 / over-repair 0 |
| V3 (no cap) | 0 / – / over-repair 15 | 0 / – / over-repair 0 |
| V4a, V4b (null) | 0 / – / repair under p_min 0 | 0 / – / repair under p_min 0 |
| B1, X1, S1, E1, K1 | 65 / 0.0 | 0 / 3.709 |
| Z1 | 96 / 0.0 | 0 / 4.81 |
| L1 | 65 / 0.0 / due True, hour 16.5 | 0 / 3.709 / due False, hour None |
| L0 (null) | 0 / – / due True, hour 16.25 | 0 / – / due True, hour 16.75 |
| F1 | 61 / 0.0 | 0 / 3.709 |
| P1 | 12 / 0.0 / DHW 5.25 kWh outside | 0 / 0.055 / DHW 6.75 kWh outside, `dhw_floor_breach_c` None |
| P2 | 12 / 0.0 | 0 / 0.0 |

## Head

`b44971daef9807dfc31a47bb7e75410319cec967` merges origin/main `cd983524fb` (#4159) into this PR's previous head `68cdfe15f52d6bcbe191ea4a000871c368b300a2`, measured 2026-12-12T21:10Z. No hunk was resolved by hand: `tests/closures.json` merged through the `ledgermerge` driver (union: `tests/harness_headers.py`'s closure gains main's `dev/audit/rounds/round11/D12-survey-p3/curve_learner_no_surface.py`; `tests/optimality.py` takes main's `seconds` 311.9). The merge moves neither `tests/structure_budgets.json` nor the claim files. At b44971da: `tests/structure.py` STRUCTURE RATCHET PASSED; `closure.py no-copies` clean; `git merge-tree --write-tree origin/main HEAD` exits 0. `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh` reads `MODE: SCOPED -- 36 script(s) run, 5 scoped out` and fails one script, `tests/golden.py` under run.sh's default `GOLDEN_MODE=strict` (55 of 56 GOLDEN SCENARIOS CHANGED). The same strict run at origin/main `cd983524` prints the same 55 of 56, rc 1, so the red is this environment's solver build, not the merge; the drift check against the merge base, `tests/env_drift.py origin/main`, is ok in the same gate run. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` rc 0 at b44971da; `tests/mutation_table.py --pin-killed --base origin/main` prints PIN KILLED: nothing to pin.

`fc29bbbbe50aa442a29de639793ae4a773e8658d` merges the authored code head `8a9b3375c480f28526f3b4ab69c67f71de4cc73a` and then merges origin/main `c38f80355b` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`fc29bbbbe50aa442a29de639793ae4a773e8658d` re-keys 1 `## Unpinned sites` line(s) the main merge moved from `8a9b3375c480f28526f3b4ab69c67f71de4cc73a`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/optimizer.py:5298 GUARD_OFF -> custom_components/heatpump_optimizer/optimizer.py:5292 GUARD_OFF.

`8a9b3375c480f28526f3b4ab69c67f71de4cc73a` merges origin/main `b6d33394` (#4245, the replay `cpu_ratio` re-derivation) into this PR's previous head `086f44ce1c85ed0909b2489396ed740f61128938`, measured 2026-12-12T18:40Z against origin/main `b6d3339453a3f6c1506da57cf74d2e717871498e`. `git merge-tree --write-tree origin/main 086f44ce` reported a conflict in three files, each resolved by union: `tests/replay_cost_draws.tsv` keeps main's 28 nightly owner draws and this branch's job 146685971237 row, inserted in `created` order; `tests/replay.py` keeps main's `COST_BUDGETS` owner figures (`cpu_ratio` 802.1454, `loop_cpu_ratio` 0.2275) and comment, plus three comment lines naming this branch's draw; `.github/workflows/tests.yml` keeps main's replay `timeout-minutes: 79` (this branch had 65, under main's). `tests/closures.json` merged through the `ledgermerge` driver. No production line moved.

`16f883df0a0bda82bd17d09015858a187d465492` merges origin/main `dc0facbae7` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`16f883df0a0bda82bd17d09015858a187d465492` re-keys 1 `## Unpinned sites` line(s) the main merge moved from `7351bd8f47f519c83aae4ba2b4d5892d31528bc5`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/optimizer.py:5299 GUARD_OFF -> custom_components/heatpump_optimizer/optimizer.py:5298 GUARD_OFF.

`e407d2bc72bd1a67047dd59767f5eaa7aaf33947` merges the authored code head `57845a6df64b803efc2e01fe57f9dce13e7ff810` and then merges origin/main `edae518476` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`57845a6df64b803efc2e01fe57f9dce13e7ff810` is this PR's head, measured 2026-12-11 against origin/main `1a856f0080e725383b6bbf7d7285839aa7bb9e7b` (#4238 merged). Three commits on `d5f41cffdbcbc452135609c83477b4b92b2c20b2`:
- `234921a238` merges origin/main `1a856f00` into d5f41cff. `git merge-tree --write-tree origin/main d5f41cff` reported a conflict in `custom_components/heatpump_optimizer/optimizer.py`. One hunk is resolved by hand, and it is the only one the delta reviewer reads. In `HeatPumpOptimizer`'s result assembly (the method that builds `OptimizationResult`, after `room = upper_temps if … two_zone_enabled …`), this branch added `idle_caps = _idle_caps(h.power_caps_extra, _duty_floor(self))` and main added `source_report = fuel_report(h.source_cost, source_kw, h.dt)` at the same spot. The resolution keeps both lines, this branch's first. They are independent locals: `idle_caps` feeds the two reason classifiers and `source_report` feeds `source_kw_schedule`/`source_fuel_cost`. Every other file merged through git or its driver. `tests/structure_budgets.json` took the lower cap on both moved keys (`class_excess_loc`, `module_excess_loc`). The claim files are byte-identical to main.
- `6e396de0f5` re-derives `tests/closures.json`. It starts from main's file, then runs `./tests/derive_closures.sh --single tests/harness_headers.py` and `--single tests/features_plan.py`, both rc 0. Its diff to main is the three `dev/audit/rounds/round11/D12-survey-p3/` entries in `tests/harness_headers.py`'s closure. This diff touches `.github/workflows/tests.yml`, so `closure.py select` reads `MODE: FULL` and no other script's set was re-derived; CI's closures lane covers the rest.
- `57845a6df6` deletes `tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json`, an `equivalent` mark that main's e4ede30b9a recorded on the line `if extra.size < n_steps:`. This PR's `np.pad` payment deleted that line (`grep -c 'if extra.size < n_steps' optimizer.py` prints 0), so `tests/entities.py` refused the mark: "every mark still names a mutant this tree generates (#1217)", stale=[…CMP_BOUND 934404a3], 1 of 3073 failed at 6e396de0. At 57845a6d it reads ALL 3073 ENTITY CHECKS PASSED.

Re-run at 6e396de0, entities.py at 57845a6d (`PYTHONPATH=tests/hastub`), rc each: `tests/structure.py` 0 (STRUCTURE RATCHET PASSED); `tests/features_plan.py` 0 (ALL 240 FEATURE CHECKS (PLAN SEAM) PASSED, main's checks included); `tests/typing_ruler.py` 0 (ALL 12 PASSED); `tests/entities.py` 0 (ALL 3073 ENTITY CHECKS PASSED); `tests/doc_claims.py` 0 (ALL 473 checks PASSED); `tests/mutation_table.py --pin-killed --base origin/main` 0 (PIN KILLED: nothing to pin, 0 new unpinned sites against 1a856f00). `git diff --quiet origin/main HEAD -- tests/features.py tests/features_frozen_budgets.json` exits 0, so the features freeze count is main's.

Earlier head record:

`66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea` merges the authored code head `519eaed742821ba4958c3769b025278f3c264634`.

`519eaed742821ba4958c3769b025278f3c264634` is this PR's head: a merge of origin/main `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` into `00cb6516f64e8974ab1ccb53948772e0c68266ca`, measured 2026-12-09T00:38Z. `git merge-tree --write-tree origin/main 00cb6516` exits 0 (no conflict); the merge was taken to bring the tree current, and resolves nothing by hand. No production line of this PR's diff moved; main's own `optimizer.py` changes moved the four drawn line numbers, so the line-revert proofs were re-taken at this head (`## Mutation proof`, first item).

Commits on the branch since `f12b9a61d91243fc19f4326963cefff2d66e68a8` (first parent), each with what it did:
- `30265fe149` merges origin/main `e55e4ede18` into f12b9a61; no hand resolution.
- `92e7922392` re-records `module_excess_loc` 21660 → 21657 (`recorded_at` e55e4ede) in `tests/structure_budgets.json`, at the merged tree; a decrease only.
- `bcff7a1046` records CI's clamped-owner replay draw (job 146685971237, `cpu_ratio` 601.6347, over the 589.6842 budget) as a row of `tests/replay_cost_draws.tsv`; `tests/replay.py`'s `COST_BUDGETS["owner-2026-10-30-away.json"]` moves to the rule's output over the draws including it (`cpu_ratio` 659.8715, `loop_cpu_ratio` 0.2267), and the `tests / replay` job timeout 60 → 65 min.
- `12514c2f9b` merges the bot's `0da7004eaf` (ci: merge main, origin/main `86974a4c67` into f12b9a61) into bcff7a10; its only content delta to bcff7a10 is three lines of `tools/ci/selftest_closures.json` from main.
- `13f9e49550` (github-actions) pins the killed mutants of the 9 sites under `## Unpinned sites` in `tests/mutation_ledger/killed_by/`.
- `00cb6516f6` (github-actions) merges origin/main.

Re-run at `519eaed742821ba4958c3769b025278f3c264634` (`PYTHONPATH=tests/hastub`): `tests/features_plan.py` ALL 189 FEATURE CHECKS (PLAN SEAM) PASSED; `tests/structure.py` STRUCTURE RATCHET PASSED. bcff7a10's replay budget, re-derived by `tests/replay.py`'s own rule: `derive_cost_classes(cost_draws(), "owner-2026-10-30-away.json")` returns `{'cpu_ratio': 659.8715, 'loop_cpu_ratio': 0.2267}`, equal to `COST_BUDGETS`; its null control, the same call over `git show bcff7a1046^:tests/replay_cost_draws.tsv`, returns `{'cpu_ratio': 589.6842, 'loop_cpu_ratio': 0.2154}`, the budget before. The full `tests/replay.py` run is left to CI's `tests / replay` lane. The other figures below stand as taken at the SHAs they name.

`edeb9a015f6130ebd71158d6812df2c15eb823c5` on merge base `66f542ec14fd31f3c96a57652d766bf8e838ee66`. Measured 2026-12-06 against origin/main `78efa66b59feea611d1b3cb57ff3f090f762a1e4`. `git merge-tree --write-tree origin/main HEAD` exits 0; only `tests/closures.json` merges, as a set, through its ledger driver.

cd13f5d3 is one commit on 3e8aead3: in `runs.off_under_floor`, `if off is None: return under` becomes `mask = np.zeros(0, dtype=bool) if off is None else …`. The branch was an equivalent mutant (`r113-guard-off` SURVIVED `tests/features_plan.py`), because numpy reads `None` as an all-False mask in the same union. Re-run at cd13f5d3: `tests/features_plan.py` ALL 142 PASSED, `tests/typing_ruler.py` ALL 12 PASSED, `tests/structure.py` STRUCTURE RATCHET PASSED, and the `runs.py` hand mutants (`## Mutation proof`). The figures below that name an earlier SHA were taken there; between 3e8aead3 and cd13f5d3 only that line moved.

Main's #3907 (R11-OUTSIDE-START-APPROACH, this group's named hot-file sibling on `runs.py` and `optimizer.py`) merged after the merge base. The design asks the second to merge to re-run the harness and the matrices, so they were re-run on a scratch merge of this head with origin/main 78efa66b (2d18c45892c162c515305b56ffb4e551bd619d0a; not pushed, since `merge-tree` reports no conflict). Results:
- `tests/features_plan.py`: ALL 180 FEATURE CHECKS (PLAN SEAM) PASSED, main's new checks included.
- `silent_cap_onoff.py`: every clamped arm reads 0 with and without DHW; `onoff_hi_nosilent` 48 / 42 (no cap, wall clock).
- `axes_probe.py`: over 0 on every row, breach as in the head table. V3's over-repair is 0, L1 places no cycle, and L0 places it.
- `tests/structure.py` exits 0.

## Mutation proof
- Re-taken at `b44971da`: the drawn lines sit where origin/main's `c38f80355b` merge (fc29bbbb) moved them; the #4159 merge moved no `optimizer.py` line (`git diff --quiet 68cdfe15 b44971da -- custom_components/heatpump_optimizer/optimizer.py` exits 0). `mutant_run.py --probe --diff cd983524...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:<L> LINE_REVERT' --cmd 'python3 tests/features_plan.py'` (`PYTHONPATH=tests/hastub`), one line per `--list` LINE_REVERT (`--list` draws exactly these four):
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:2600 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4168 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4177 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:5340 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- Re-taken at `8a9b3375`: origin/main's `086f44ce` merge moved each drawn line by one, and the b6d33394 merge moved none. `mutant_run.py --probe --diff b6d33394...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:<L> LINE_REVERT' --cmd 'python3 tests/features_plan.py'` (`PYTHONPATH=tests/hastub`), one line per `--list` LINE_REVERT (`--list` draws exactly these four):
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:2607 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4174 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4183 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:5346 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- Re-taken after the main merge. Main's own `optimizer.py` changes moved the drawn lines, and `optimizer.py` is identical at 6e396de0 and 57845a6d. `mutant_run.py --probe --diff 1a856f00...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:<L> LINE_REVERT' --cmd 'python3 tests/features_plan.py'` (`PYTHONPATH=tests/hastub`), one line per `--list` LINE_REVERT:
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:2607 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (`_dhw_reason_list`'s `caps=caps`)
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4175 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (space classifier `caps=idle_caps`)
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4184 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (the `idle_caps` argument to `_dhw_reason_list`)
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:5347 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (call 2's `floor` binding)
- The earlier items below name line numbers from before the merge.

- Re-run at `519eaed742821ba4958c3769b025278f3c264634`, where main's own `optimizer.py` changes moved the four drawn lines (2592, 4107, 4116, 5281 below are their numbers at the earlier head): `tools/audit/seat/mutant_run.py --probe --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:<line> LINE_REVERT' --cmd 'python3 tests/features_plan.py'` (`PYTHONPATH=tests/hastub`):
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:2598 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4115 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4124 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:5284 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `tools/audit/seat/mutant_run.py --probe --diff 66f542ec14fd31f3c96a57652d766bf8e838ee66...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:4107 LINE_REVERT' --cmd 'python3 tests/features_plan.py'` (`PYTHONPATH=tests/hastub`): `PROOF custom_components/heatpump_optimizer/optimizer.py:4107 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`. The mutant is the space classifier reading `h.power_caps_extra` again; the check that fails is "a step capped under p_min publishes idle_fuse on both channels".
- The other three line reverts the diff draws, each by the same `--probe` command and check:
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:2592 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (the DHW classifier reading `h.power_caps_extra`)
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:4116 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (`_dhw_reason_list` called without the caps)
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:5281 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (`changed = False` without the floor, so call 2 raises on the V3 row)
- The fix's own lines are not 1:1 edits, so they are mutated by hand: `mutant_run.py --spec <10 mutants> --cmd 'python3 tests/features_plan.py'`. It printed `SURVIVED NULL` and then KILLED on all ten (with the three site mutants under the unpinned-sites section, 13 KILLED, all at 3e8aead3's tree; the `runs.py` ones again at cd13f5d3, KILLED):
  - `call1-revert`: `off_steps = limits.off_steps`. It reds every capped clamped row, which is the fix reverted.
  - `call1-floor-unconditional`: the floor read as `min_electrical_power` whatever the clamp. It reds the modulating null row.
  - `call2-drop`: the repair's zeroing as `if False:`. It reds V3.
  - `reasons-space-revert`, `reasons-dhw-revert`: each reds the reason row on its channel.
  - `pred-cmp-le` (`<=`) and `pred-slack-drop` (`< floor`): each reds "a cap within float noise of the floor, or exactly 1e-9 under it, is not under it".
  - `pred-union-drop`: the Off mask is dropped from the union. `pred-pad-truncate`: n = caps length. `pred-none-floor`: no `floor is None` guard. Each reds a predicate unit row; the last also reds the modulating rows.
- At the base: head's `tests/features_plan.py` copied onto a worktree of 66f542ec14fd31f3c96a57652d766bf8e838ee66, run with `heatpump_optimizer.runs.off_under_floor` replaced by identity before the script: `23 of 142 FEATURE CHECKS (PLAN SEAM) FAILED`. The 23 are all of this span's checks except its five null rows: the identity row, M, P-low, V4 and the negative cap, whose clip already existed at base. The 114 checks the script held before the span pass. Without the stub, the span raises `AttributeError: module 'heatpump_optimizer.runs' has no attribute 'off_under_floor'`.

## Null control

- No cap and no throttling valve: the predicate returns its own argument and call 2 is not reached. At 3e8aead3, `GOLDEN_MODE=drift GOLDEN_REF=66f542ec14fd31f3c96a57652d766bf8e838ee66 PYTHONPATH=tests/hastub python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 66f542ec14fd31f3c96a57652d766bf8e838ee66`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`. `tests/env_drift.py`: `NO STALE FIXTURE: 5 committed fixture(s)`. Both claim files are byte-identical in `git diff 66f542ec14fd31f3c96a57652d766bf8e838ee66...HEAD`.
- Null rows that pass at base and head: M (modulating), P-low (p_min 1.2), V4 (repair at p_min 1.2), L0 (no cap), F0 (cap = p_min), the negative cap, and the predicate's identity row.
- The harness's own perturbations: `onoff_lo` (p_min 1.2) and `mod_hi` (modulating) read 0 at both ends. `onoff_hi_nosilent` (no cap) reads 46 | 47 with DHW and 40 | 42 without it. The harness builds prices from `now`, so the uncapped arm moves with the clock and not with the fix; it carries no cap, so the predicate cannot reach it.

## Figures

- Merge of b6d33394, at `8a9b3375`. `python3 -c 'derive_cost_classes(cost_draws(), "owner-2026-10-30-away.json")'` (tests/replay.py) over the union `tests/replay_cost_draws.tsv` returns `{'cpu_ratio': 802.1454, 'loop_cpu_ratio': 0.2275}`, main's recorded pair. Null control: the same call with this branch's job 146685971237 row removed returns the same pair, and with that row's 601.6347 doubled it returns `{'loop_cpu_ratio': 0.2275}` with no class-free `cpu_ratio`, so the call reads the row.
- `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh` at `8a9b3375`: `MODE: SCOPED -- 36 script(s) run, 5 scoped out`, ending `38 TEST SCRIPT(S) PASSED; 4 SCOPED OUT AND NOT RUN`, exit 0. `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (0 new unpinned sites against b6d33394).
- `PYTHONPATH=tests/hastub python3 tests/replay.py` on this 4-core box: `2 of 206 replay checks FAILED` at `8a9b3375` (owner `loop_cpu_ratio` 0.2641 over 0.2275; synthetic `cpu_ratio` 2.462 over 2.084 and `loop_cpu_ratio` 0.1769 over 0.1527; ruler ref_ms 30.71, owner class None). Control: origin/main `b6d33394` on the same box reads the same two checks red (owner `loop_cpu_ratio` 0.2321; synthetic 2.515 and 0.1797; ref_ms 30.66). Both runs shared the box with other jobs (stress.py at the head, the mutant probes at main), so the box's figures do not grade the merge; CI's replay lane does. CI at the previous head 086f44ce (job 150716437658) read owner `cpu_ratio` 603.5299 and `loop_cpu_ratio` 0.2013, under both budgets.

- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py` (the finding's harness, byte for byte from 66fcb7282b64's Appendix A) at the merge base and at 7286fe66 (production identical to the head but for `_idle_caps`'s `or caps is None` and the cd13f5d3 line): `RESULT over_cap_onoff_hi` 65 → 0, `over_cap_onoff_2p2` 65 → 0; with `--nodhw`, `over_cap_onoff_2p2` 56 → 0 and `onoff_hi` 0 → 0. At the base the no-DHW plan held 2.1 kW, under p_min (`running_levels=[2.1]`); at the head it is 0.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/axes_probe.py` at the base and at 7286fe66: the coordinator table above.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at cd13f5d3: ALL 142 FEATURE CHECKS (PLAN SEAM) PASSED (114 before this span, plus 28).
- `python3 tests/structure.py --record` (commit 3e8aead3): `class_excess_loc` 16992 → 16981, `module_excess_loc` 21669 → 21666; no row moved up. Before the payment, `python3 tests/structure.py` read `class_excess_loc 16997 > 16992 (+5)` and `module_excess_loc 21682 > 21669 (+13)`. At cd13f5d3: STRUCTURE RATCHET PASSED.
- `python3 tools/audit/archscore/score.py --diff 66f542ec14fd31f3c96a57652d766bf8e838ee66` at cd13f5d3: Architecture score: dS +0.0000 NULL.
- `python3 tests/closure.py select --diff 66f542ec14fd31f3c96a57652d766bf8e838ee66` at b91f8640: MODE: SCOPED -- 35 script(s) run, 5 scoped out. Every `scope.run` name but `tests/stress.py` ran locally with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`. `tests/stress.py` is left to CI's mutation check, as fixer.md step 5 and the owner's scoped-prepr ruling direct. Each exited 0, with its last line:
  - on one sequential run over the working tree, which moved from 7286fe66 to 3e8aead3 while it ran (the production between them differs only in `_idle_caps`'s `or caps is None`, which changes no value): `tests/optimality.py` ALL 85 OPTIMALITY CHECKS PASSED; `tests/manual_plan.py` ALL 132; `tests/block_duty.py` ALL 249; `tests/edge.py` ALL EDGE CASES PASS; `tests/plan_view.py` OK; `tests/finite_boundary.py` ALL 127; `tests/guard_pins.py` ALL 444; `tests/backtest.py` ALL 25; `tests/validate.py` NO ISSUES; `tests/doc_claims.py` ALL 449 (after the docs commit 7387896a); `tests/arch_score_head.py` ALL 18; `tests/features_model.py` ALL 66; `tests/features_surface.py` ALL 507; `tests/features_inputs.py` ALL 15; `tests/features_actuation.py` ALL 105; `tests/config_flow_steps.py` ALL 765; `tests/cycle_lane.py` ALL 25; `tests/debug_collect.py` ALL 194; `tests/deployment_shape.py` ALL DEPLOYMENT SHAPE CHECKS PASSED; `tests/boost_drift_replay.py` ALL 46; `tests/boost_duration.py` ALL 72; `tests/solar_alignment.py` ALL; `tests/wood_advisor.py` ALL 28; `tests/features.py` ALL 6460 FEATURE CHECKS PASSED; `node tests/card.mjs` ALL CARD CHECKS PASSED; `node tests/card_drift.mjs` identical in all 50 states.
  - at b91f8640 (the move, before the budget record): `tests/entities.py` ALL 2896 ENTITY CHECKS PASSED; `tests/features_plan.py` ALL 142; `tests/harness_headers.py` ALL 112; `tests/typing_ruler.py` ALL 12 typing-ruler source checks PASSED; `node tests/md_tables.mjs` `doc_misrendered_lines=0`.
  - at 3e8aead3: `tests/golden.py` and `tests/env_drift.py` (under `## Null control`); at cd13f5d3: `tests/features_plan.py`, `tests/typing_ruler.py`, `tests/structure.py` (`## Head`).
  - On that first run, `tests/entities.py` read 5 of 2896 FAILED, all from the `tests/features.py` freeze, because the span was then appended there. `tests/typing_ruler.py` read 1 of 12 FAILED, an `arg-type` in `_idle_caps`. Both are repaired in the head and re-run above.
- `python3 tools/pr/ci_predict.py` at cd13f5d3: CI PREDICT: no closures, fast, governance or instrument red predicted against 66f542ec14fd. Earlier it read UNCLASSIFIED for the three harness files and STALE PIN for three `_build_space_power_caps` GUARD_OFF pins (934404a3, b1d590d7, b32fb946). The harness files joined `tests/harness_headers.py`'s closure through `bash tests/derive_closures.sh --single tests/harness_headers.py`. The pins were deleted, because they named lines the ratchet payment rewrote.
- `vacuous_probe.py` (from `proto/vacuous-probe`) `--repo . --head HEAD --base 66f542ec14fd31f3c96a57652d766bf8e838ee66 --body <this body>`: `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)`. Its null control is the same command on this body before the three further line-revert probes were recorded: `FAIL ... rule A 0, B 0, C 3`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <this body>` at 519eaed742821ba4958c3769b025278f3c264634: rc=0; `PR-BODY: 0 error(s)`; `STRUCTURE RATCHET PASSED`; CI PREDICT: no closures, fast, governance or instrument red predicted against 2d1d24a48c9c; CARRY-AUDIT 5 routed, 0 unrouted. `vacuous_probe.py --head HEAD --base 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` on this body: `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)`. The closures and code steps are skipped by the owner's scoped-prepr ruling, not by a failure.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <this body>` at cd13f5d3: rc=0; `PR-BODY: 0 error(s)`; CI PREDICT: no closures, fast, governance or instrument red predicted against 78efa66b59fe (at HEAD merged with origin/main). The closures and code steps are skipped by the owner's scoped-prepr ruling, not by a failure.
- Sibling seams, rule `grep -n "power_caps_extra\|caps(" custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/silent_mode.py` (the survey's enumeration), each with its disposition:
  - `optimize`, the `limits.power_caps_extra` read: call 1, closed here.
  - `_build_space_power_caps`: receives the widened Off mask (0 there). Unchanged in logic and paid.
  - `_dhw_build`: Off door (forced off), and its scalar `p_run_cap`, measured below and carried.
  - `_space_scope` / headroom: 0 arrives through `power_caps`. Unchanged.
  - `_space_breach_due` / `_publish_breach_reports`: breach published, as before, whenever caps exist.
  - The two classifiers: changed (`_idle_caps`).
  - `_settlement_caps`: temperatures, not power. Out of this predicate's domain.
  - The field declarations: unchanged.
  - The throttled-buffer repair: call 2, closed here.
  - `silent_mode.caps`: producer, unchanged.
- The predicate's input domain, in the unit rows: floor None, caps None, no sub-floor step (identity object), off None, union, a mask shorter than the caps (padded), caps shorter than the mask (padded), and caps at floor − 1e-12, floor − 1e-9 and floor − 2e-9.
- `_dhw_build`'s scalar `p_run_cap = min(caps)`, measured with the golden house (p_min 3.0, p_max 3.5) at the base and at 7387896a. With step 0 capped at 0.0 and the rest at 3.5, the clamped DHW plan is 66.0 kWh at the base and 65.25 at the head, against 12.0 uncapped. On a modulating pump it is 2.2 kWh at both ends, against 8.6 uncapped. With step 0 capped at 2.1 it is 14.25 kWh (clamped) and 9.3 kWh (modulating) at both ends. This predates the change and is carried below.

## Unpinned sites

`ci_predict.py` lists 9 added sites as `tests / mutation ADDED UNPINNED`, numbered on HEAD merged with origin/main 78efa66b59fe (main's #3907 added lines above them). Each is in `custom_components/` and pinned by `mutation-autofix`. Each was run as a hand mutant against `tests/features_plan.py` and KILLED (`## Mutation proof`; the `runs.py` ones again at cd13f5d3). A tenth site, `if off is None: return under`, SURVIVED as an equivalent mutant and was deleted (`## Head`):
- `custom_components/heatpump_optimizer/runs.py:108 GUARD_OFF`: `pred-none-floor`, plus the identity unit row.
- `custom_components/heatpump_optimizer/runs.py:110 CMP_BOUND`: `pred-cmp-le` and `pred-slack-drop`.
- `custom_components/heatpump_optimizer/runs.py:111 GUARD_OFF`: `r111-guard-off`, killed by the identity unit row ("returns its own argument when … no sub-floor step"), which `is`-compares the result.
- `custom_components/heatpump_optimizer/runs.py:114 CLAMP_DROP`: `pred-pad-truncate`.
- `custom_components/heatpump_optimizer/runs.py:115 RETURN_DEL`: `pred-union-drop`, plus every union and padding unit row.
- `custom_components/heatpump_optimizer/optimizer.py:2369 RETURN_DEL` (`_idle_caps`): `o2365-return-del`, killed by the reason row.
- `custom_components/heatpump_optimizer/optimizer.py:4976 GUARD_OFF` (the payment's single ceiling build): `o4975-guard-off`.
- `custom_components/heatpump_optimizer/optimizer.py:4997 CLAMP_DROP` (the clip on the external caps): `o4996-clip-drop`. It first SURVIVED; the check "a negative external cap reads as 0 in the space ceiling, and the plan stays at 0 there" was added, and the same run then printed KILLED.
- `custom_components/heatpump_optimizer/optimizer.py:5292 GUARD_OFF` (call 2): `call2-drop`, killed by V3.

## Red checks

- `gate` and `tests / fast (3.14, 2/4)` at d5f41cff (run 48696090661): main's inherited tests/features.py freeze red (106245 lines over the 106244 recorded). Hotfix #4238 cured it on main, and head 6e396de0 merges that fix. This diff does not touch tests/features.py or tests/features_frozen_budgets.json.

- `tests / closures`, `tests / closures-autofix`: main's inherited red, not this diff's. `tests/closure.py` reads `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py` on origin/main itself; the hotfix #4230 (r11-hotfix-closures-verify-eight) owns it. This diff touches neither `tests/entities.py` nor `tools/audit/seat/verify_eight.py`; its `tests/closures.json` change only adds three `dev/audit/rounds/round11/D12-survey-p3/` harness entries.
- `tests / nightly-status`: main's nightly slow-lane red, read by every pull request's status at this head; it is not this diff's, and it is not in `merge_train.py owed-reds`.
- `tests / mutation`: no longer predicted. The 9 added sites under `## Unpinned sites` were pinned by `mutation-autofix` in `13f9e49550` (ci-autofix.md), and `prepr.sh`'s ci predict at 519eaed7 reads no closures, fast, governance or instrument red and no unpinned site. Cheaper detector: `ci_predict.py` names every site locally in about 11 s, and each site was mutated by hand and killed before the first handoff; no new detector is owed.

## Forward-carry

- Carry 0 (body item bf7add7b, the routing note): not built here; it is a routing note, not code. The orchestrator's ruling under mandate 6893738184 cut the live group R11-D12-clamped-floor for Carry 1, Carry 2 and Carry 3. Carry: dismissed: routing note answered by the orchestrator's ruling under mandate 6893738184
- Carry 1 (body item cdd1a448, `coordinator._capacity_caps` floor under p_min on a clamped install): not built here. Measured residual: row src-env, the envelope cap on its floor of 2.1 kW at p_min 3.0 now plans the pump off at those steps (over 82 → 0, breach > 0), against `_capacity_caps`'s docstring "can never take the pump away"; the proposed `max(floor, p_min)` is a `coordinator.py` change outside this group's files. Carry: R11-D12-clamped-floor
- Carry 2 (body item cf3de0a9, the config-flow silent-mode fraction whose ceiling is under p_min): not built here. Measured residual: row src-silent (fraction 0.6, p_min 3.0) plans the pump off in the window (over 82 → 0); the step accepts that fraction without refusal or warning. Carry: R11-D12-clamped-floor
- Carry 3 (body item eadb0f39, `_dhw_build`'s scalar `p_run_cap = min(caps)`): not built here, and unchanged by this PR (Figures, last line). Measured residual: one step capped at 0.0 moves the clamped DHW plan from 12.0 to 66.0 kWh at the base and 65.25 at the head, and the modulating plan from 8.6 to 2.2 kWh at both ends. Carry: R11-D12-clamped-floor

## Friction

- replay-local-box: unenforced: `tests/replay.py` cannot read green in this cloud box at origin/main b6d33394 itself (Figures), so the brief's "it must pass" was checked as "fails identically at main". Carry: dismissed: a box-class limit, CI's replay lane grades the head
- fixer-design-test-home: contradiction: the design's evidence plan (b1447599, "Failing tests first, tests/features.py") names the frozen script; `features_freeze.py` refuses a new span there, and that showed only when `tests/entities.py` ran (961 s), after the span and its mutation runs were built on it. Carry: dismissed: the refusal names the seam script and its home rule, and this PR moved the span; the design note is a one-off record, not a brief a later stage reads

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none







