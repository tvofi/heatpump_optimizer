The solver prices `max_temperature` as firmly as the minimum, and plans a valve hold only where something can carry it out.

- **#4450**: a kelvin over `max_temperature` costs what a kelvin under the minimum costs (ten times the squared breach plus the linear price, per zone), as the setting's help text says.
- **#4586**: a valve hold is a candidate only when `mixing_valve_write_entity` is set (`ThermalParameters.valve_write_configured`, false unless configured). The mode stays `smart_write`, so the card and the setup page still offer the missing entity.
- **#4690**: `_shipped_and_received` returns both combined draws, and `_build_result` adds the hot water through the same helper.
- **#4570**: the solve certificate also covers seven hot-water days. Two hold a gap over the bar and are recorded in `_CERT_CLAIMS` with the refusal each falls under (#1293, #4713).
- **#4713**: refused as a production start and claimed, the outcome the approved design allows. The certificate now races the start at three quarters of the headroom and sees the gap on `dhw|two|winter_moderate|winter_cold`. The issue's closed-loop reading had that start earn no money its flat twin did not. A family of several levels was not measured.
- **#4590, in part**: a branched first solve keeps each finished descent by everything it reads and never repeats one. The memo replaces `_lowest_arm`'s own cache. The issue stays open: a priced switch still multiplies the solve's work.
- The hot-water solve races the reference's 0.35x start in one zone too. With the ceiling priced firmly, a one-zone away day shipped above it without.

- **The flat-price tank oracle** (`tests/physics_metamorphic.py`, from #4835) passed unexpectedly here, so it is rewritten on a fixed plan. The defect it names is not repaired: the settlement and the objective still credit tank heat at the COP of the tank's hottest charge, 70 C, and not at the COP it was bought at.

### The flat-price tank oracle

The old check read the plan the solver shipped, and that plan is not a property of the code alone. One box (Xeon at 2.10 GHz, model 207; numpy 2.5.5, scipy-openblas 0.3.34.237.2), nothing else running; main is 733cc7fc7f, #4871 is 574dcc80bc merged with it. Haswell was run five times per tree, alternating, with identical readings; each other setting once.

| OpenBLAS setting | main: saving, tank, objective | #4871 merged with main |
|---|---|---|
| Haswell, 4 threads | 1.6533, 26.60 to 48.23 C, 19.6143 | 0.0000, 26.60 to 26.60 C, 21.1272 |
| Haswell, 1 thread | the same | the same |
| SkylakeX, 4 threads | 1.6533, 26.60 to 48.24 C, 19.6142 | the same |
| Nehalem, 4 threads | 0.0000, 26.60 to 26.60 C, 21.1272 | the same |

So main moves with the kernel, and #4871 also moves the check by itself. Main's charging plan takes the room 0.008 K over `max_temperature`. #4450 prices that: the plan's objective goes from 1.5125 below holding to 0.0234 above it. With #4450's two single-zone ceiling terms put back, the solver reads 1.6533 again on Haswell.

That is a side effect. A plan that holds and charges only in the last step still scores 0.7676 below holding on #4871; its solver does not find it. The solver on #4871 does book a flat-price saving elsewhere, for instance 3.1193 with a 500 L tank and 1.1504 with the stock 300 L tank and a 21.5 C ceiling (28 of 36 cells over ceiling 21, 21.5, 22 C, tank 300, 500, 750 L, outdoor 0, 7 C, price 0.5, 1.5).

The check now takes one fixed plan, no solve: hold the house, then full power in the last step. It compares what the charge costs with what the settlement and the objective each credit it. Both controls:

| production code | kernel | settlement | objective | new control check |
|---|---|---|---|---|
| main, this head | Haswell, SkylakeX, Nehalem | expected failure (over-credits) | expected failure (over-credits) | passes |
| this head, both terms priced at the tank's end-temperature COP | Haswell, Nehalem | saving -0.0677: unexpected pass, red | saving -0.1310: unexpected pass, red | passes |
| this head, settlement alone repaired | Haswell | unexpected pass, red | expected failure | passes |
| this head, objective alone repaired | Nehalem | expected failure | unexpected pass, red | passes |

Both stay strict and no tolerance is loosened. The control check prices the same charge at the end-temperature COP inside the suite and reads no saving.

Two approved designs were built, measured and left out. Each is carried to a design revision with its reading:

- **#4451**: a pull that is one-sided in setback steps leaves nothing asking the plan to cool. A holiday night saved at 18 C was planned at 19.5 C, against `R11-OWNER-COMFORT-HOLIDAY-BAND` (`tests/entities.py`). #4770 counts it as a member and stays open with it.
- **#4658**: the refill price's slope in the room's end temperature multiplies every store's deficit, and `tests/backtest.py` read the 750 L store earning less than the flat null on a typical winter day.

Also not built:

- **#3785** stays open: the design leaves its closing to the orchestrator.
- **D7-s2-06** waits for the N-order-coupling barrier, which is not on main (pull request 4839 is open).
- **D0-s3-02, D0-s1-02, D0-s1-03, D2-s3-06**: the round-12 register holds an id, a verdict, a severity and a class for each, and no claim, harness or reading was found on any ref. There is nothing to re-verify at main.

**Open question for the owner.** Six goldens are claimed; they move alike under OpenBLAS's Haswell, Zen and SkylakeX kernels. `capacity_tariff` and `valve_storage_small_tank` move under SkylakeX and Nehalem only, so a name claim would read stale on the others and none is made. On a runner with AVX-512 `tests/env_drift.py` therefore reports both as unclaimed. The mechanism for that is a standing `may-drift` entry, which loosens the guard.

**Measured, and no entry made.** The condition for a `may-drift` entry was that exactly these two fixtures move and that neither plan gets dearer or leaves its comfort band. The first half holds: `tests/env_drift.py --all 9f4fa043ef` at `1d8f7cf780` reports `capacity_tariff` (594 leaves) and `valve_storage_small_tank` (819 leaves) as unclaimed under SkylakeX, and none under Haswell. The second half fails on `valve_storage_small_tank`. Each tree's shipped plan, scored in the solver's own true objective with one BLAS thread; main's objective and this PR's give the same numbers to six decimals:

| fixture | kernel | main's plan | this PR's plan | difference |
|---|---|---|---|---|
| `capacity_tariff` | SkylakeX | 72.976330 | 72.637198 | -0.339132, cheaper |
| `valve_storage_small_tank` | SkylakeX | 77.910251 | 78.002736 | +0.092485, dearer |
| `capacity_tariff` | Haswell | 72.976330 | 72.976330 | none, the same plan |
| `valve_storage_small_tank` | Haswell | 78.010759 | 78.010759 | none, the same plan |

Started from the other tree's plan, one start, each tree's solver returns that start unchanged (0 iterations, line search `ABNORMAL`): on `valve_storage_small_tank` this PR from main's plan 77.910251, main from this PR's plan 78.002736; on `capacity_tariff` 72.976330 and 72.637198. So which of the two a tree ships is a matter of the starting points.

No plan leaves its comfort band: the largest breach on either tree is 3.6e-7 K. An entry would also need both names in `MAY_DRIFT_ALLOWED` (`tests/env_drift.py`), which holds neither. A CI runner that picks the SkylakeX kernel still shows `tests/env_drift.py` red on these two, and the choice stays with the owner.

Alternatives considered: rewriting `smart_write` to `manual` loses because it hides the missing entity; starting the unpriced descent from two points loses on the plan it ships (Figures).

Departure from the approved design: `_lowest_arm`'s `through` takes the arm alone, because the memo does what its second argument did. Two effects follow. A single arm reports its own descent's status, not the both arm's. If one descent of the both arm raises, the single arms still run.

Closes #4450
Closes #4570
Closes #4586
Closes #4690
Closes #4713
Closes #4766

#4766's class has no enumerator that moves under its own perturbation (`dev/audit/config/class_ratchet.json`, `void`), so it closes on its members #4570 and #4713.

### Setups

| setup | behaviour | cell |
|---|---|---|
| no hot water, one zone | the ceiling pays the floor's price | `tests/features_plan.py` R12 #4450, one zone |
| several zones | each zone pays the full linear price at both bounds; the quadratic is averaged | R12 #4450, two zones, each zone alone |
| separate hot-water tank | as above; descents are not repeated | R12 #4590 |
| combi tank | the memo is kept per tank flux, which the objective carries | `tests/features_plan.py` combi branch checks |
| hybrid (second source) | fuel term unchanged | `tests/golden.py` `wood_coil` |
| `smart_write`, write entity absent / present | no hold planned / as before | R12 #4586 |

## Head

`00adb22ce8979fcbc45216b13846088acdfbb644`, 2026-12-24T09:31Z, merges `1a9285d3d9af805f185e58afab0afbb2e6dfa2af` (origin/main `29be5a78490e575a46c17cc2798f3d868a6f12c8` with #4845 and #4908) into `7c4039cbaa55c91e9ffc2e07dc8c07d55fd95667`, and adds two commits. Until #4845 and #4908 are on main, the diff against main holds theirs too.

Resolved by hand:

- `_relaxed_plans` (`custom_components/heatpump_optimizer/optimizer.py`), the one textual conflict: main's `free_batch` argument moves into `_descend`, the one place that now calls the multi-start for both descents.
- `tests/features_model.py`, no textual conflict but a red one: main's wrapper around `_lowest_arm` called `through(arm, first)`, and `through` takes the arm alone here. Its assertions are unchanged.
- `tests/features_plan.py`, #4908's outlet check: `max_temp` of its fixture moves from 21.3 to 21.5 C, assertions unchanged. The check is about the pump's outlet limit, and its null arm needs an uncapped plan that charges past 55 C. At 21.3 C this PR's ceiling price stops the uncapped combi plan at 54.763 C; at 21.5 C it reads 55.729 C. The capped plans read 55.000 C at both.
- `tests/structure_budgets.json`: `methods_over_150` recorded at 12, from 13. No budget is raised.

Run on the merge with OpenBLAS's Haswell kernel, one BLAS thread:

- `tests/features_plan.py` (391 of 391), `tests/features_model.py` (479 of 479), `tests/features.py`, `tests/optimality.py`, `tests/physics_metamorphic.py`, `tests/backtest.py`, `tests/cycle_lane.py`, `tests/edge.py`, `tests/validate.py`, `tests/finite_boundary.py`, `tests/block_duty.py`, `tests/guard_pins.py`, `tests/entities.py`, `tests/structure.py`: green. The other scripts `tests/closure.py select` names for the merge were not run here and are left to CI, `tests/stress.py`, `tests/arch_score.py` and `tests/harness_headers.py` among them.
- `python3 tests/env_drift.py --all 1a9285d3d9`: no unclaimed drift. SkylakeX was not run on the merge.
- The pins under `## Unpinned sites`, each driven again on the merge.

**A hot-water shortfall this PR makes worse in some cells.** With a combi store the solver can ship a plan whose tank runs short of the hot-water draw: the space objective does not price that shortfall. The defect is older than this PR. The ceiling price of #4450 changes its size, because the plan trades preheating the tank against the ceiling. With the older comfort terms put back into the merge, the shortfall at 21.3 C and 0.1/6.0 is 0 again; with only the older start set put back it stays. One cell, 300 L combi store without an outlet limit, 0.2 kW/K, 12 h, floor 20.7 C; the reading is `dhw_breach_cost`. The processor is an Intel Xeon at 2.10 GHz (model 207, AVX-512), with OpenBLAS's Haswell kernel and one thread; the solver's basin moves with processor and kernel, and the orchestrator's box read other values on its own grid of 12 cells:

| ceiling | prices, first 4 h / after | `1a9285d3d9` alone | merge |
|---|---|---|---|
| 21.2 C | 0.1 / 6.0 | 0 | 5557.823 |
| 21.3 C | 0.1 / 6.0 | 0 | 1656.866 |
| 21.5 C | 0.1 / 6.0 | 0 | 0 |
| 23.0 C | 0.1 / 6.0 | 0 | 0 |
| 21.2 C | 0.5 / 1.5 | 617.733 | 2075.486 |
| 21.3 C | 0.5 / 1.5 | 1785.118 | 2113.587 |
| 21.5 C | 0.5 / 1.5 | 2412.359 | 138.946 |
| 23.0 C | 0.5 / 1.5 | 2412.359 | 515.893 |

It is not repaired here; `## Forward-carry` routes it.

**Release condition, set by the orchestrator:** no release carries this pull request without the hot-water repair of R12-SEAM-solver-tank-credit.

**Solve CPU.** The merge costs more CPU per solve than `1a9285d3d9` alone: 47.5 to 55.3 s in total over eight golden scenarios, +16.5 %, best of three runs with both trees side by side, on the processor above. By scenario it runs from +6.7 % (`dhw_schedule_off`) to +53.3 % (`capacity_tariff`, 1.21 to 1.85 s); `valve_storage_small_tank` holds most of the total, 38.45 to 44.37 s. The orchestrator read about 12 % on its own box.

The paragraphs below describe earlier heads, and "this head" in them means the head each names.

`7c4039cbaa55c91e9ffc2e07dc8c07d55fd95667` adds one commit to this PR's previous head `1d8f7cf7803437ba84e21ad6212e92a7fbfd172e`: 11 rows under `tests/mutation_ledger/killed_by/`, no other file. They pin the 12 mutants under `## Unpinned sites`. No production line and no test changed, so every reading below taken at `1d8f7cf780` describes this head's production code too. `python3 tests/structure.py` and `python3 tools/pr/ci_predict.py --base 9f4fa043ef` were green at `7c4039cbaa`.

`1d8f7cf7803437ba84e21ad6212e92a7fbfd172e` merges origin/main `9f4fa043ef` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`e824af7d227cb56548c238fdc89c8e7c3411a516` merges the authored code head `a1a4c839f4973e08d2d76f3a9fd27e2b52d7080f` and then merges origin/main `9f4fa043ef` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`a1a4c839f4973e08d2d76f3a9fd27e2b52d7080f` holds the merge of origin/main `7fb57fa32cdc2803d5f64a077bd7abc2009dc0dd` into this PR's previous head `da424242e6c0f398eb4fe7ede48437b7be27a809`, 2026-12-24T03:49:33Z.

One file conflicted, `tests/features_plan.py`: both sides add a section at the end of the file. Both are kept whole, this PR's first, then main's R12-SEAM-cycle section. `tests/structure_budgets.json` was merged by its driver and both sides' reductions add up: `class_excess_loc` 16247, `module_excess_loc` 21425, `in_function_copies` 8. No budget is raised.

This PR's own diff, `git diff <main> <head> -- <paths> | git patch-id --stable`, before (`d46b45d398`, `da424242e6`) and after (`7fb57fa32c`, the merge commit `5c0db9c828`):

| paths | before | after |
|---|---|---|
| `custom_components` | 43f9cf24b5c857562a9cbfa1cd361ceda48e22a2 | the same |
| all but the two files above | 8fc2d1cc7efaf47e31977de37f1c10038488042e | the same |
| everything | a099a91605f97ab254e206526f9328146738753a | 42ee80b4421d43116a3f20aabd76993d261e7a49 |

The last row moves with the surrounding lines of the new section and with the two budget totals. The lines this PR adds to and removes from `tests/features_plan.py` are the same before and after.

One commit follows the merge: `dev/audit/config/scopes.json`, the same bytes as #4843's 69b4891c. D5 seat s10 takes `tools/release/**` from s2. Merged with main `7e94959a`, s2 would hold 4517 units of comment text against a cap of 4500, and main alone holds 4505; with the move s2 holds 4345 and s10 3999. The cap is not moved.

Re-run on the merge commit `5c0db9c82805761067f8094cb005f4624e074046`; the commit after it reaches `tests/entities.py` alone (`tests/closure.py select`), which was run again on this head (Intel Xeon with AVX-512, OpenBLAS's Haswell kernel, one BLAS thread, numpy 2.5.5, scipy 1.18.1). `origin/main` is `7fb57fa32c` in these commands:

- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: 385 of 385, both new sections included.
- The other scripts `tests/closure.py select` names for this diff: each exits 0, `features.py` with 6487 of 6487. They include `features_model.py`, `entities.py`, `optimality.py`, `physics_metamorphic.py`, `backtest.py`, `structure.py`, `config_flow_steps.py`, `harness_headers.py` and `card.mjs`. `tests/golden.py` was left out, as `tests/run.sh` skips it in drift mode, and `tests/stress.py`, which a pull request runs only when its own files change.
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main`: no unclaimed drift, no stale fixture, 57 scenarios. The SkylakeX kernel was not re-run here; the open question above stands on its earlier reading.
- `node tests/card_drift.mjs origin/main`: identical in all 50 states.
- `python3 tools/pr/ci_predict.py --base origin/main`: the 11 sites under `## Unpinned sites`, and no other red.
- The two mutation proofs below, both `PROOF`, at unchanged line numbers.
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD`: dS +1.7199.

The paragraphs below describe earlier heads, and "this head" in them means the head each names.

`da424242e6c0f398eb4fe7ede48437b7be27a809` merges the authored code head `931981700fe94661e9c61825df1ec35d701e3d42` and then merges origin/main `d46b45d398` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`931981700fe94661e9c61825df1ec35d701e3d42` merges origin/main `d46b45d398089621ed95b75472d37d67034498f9` into this PR's previous head `8e1795104768618069658ebffff850734c8583b6` without a conflict, and adds one commit that changes `tests/optimality.py` alone, 2026-12-24T02:22:06Z. No production line of this PR changed. Re-run on this head: the whole of `tests/optimality.py` (`## Red checks`) and `tests/structure.py`, both green. The paragraphs below describe the previous head, and "this head" in them means that one.

`8e1795104768618069658ebffff850734c8583b6` merges origin/main `957fc661c1dac3969162e424fc1157738c600bd5` into this PR's previous head `bf91b888b9cf0fd508528229fe339a2011979c9f`, 2026-12-23T23:57:25Z.

One hunk was resolved by hand, in `ThermalParameters.from_config` (`custom_components/heatpump_optimizer/thermal_model.py`): this PR's `valve_write_configured` line is kept above main's three fields read from `EntryConfig`. Main's reads replace the raw reads of the same three keys, which this PR had not changed. The claim file and `tests/closures.json` were merged by their drivers, the other files by git. In `tests/structure_budgets.json` both sides' reductions add up: `class_excess_loc` 16267, `module_excess_loc` 21442, `in_function_copies` 8. No budget is raised.

The figures below were taken on this PR's own production code at 1bf589b0679396a73512ec641b9d7b7303adc92c, against main at c2f41ca8ac4e, unless a line names this head. 1ba301e0407e134b12438e1c8aac7823c6e97ce5 added `tests/physics_metamorphic.py`.

Re-run on this head:

- The scripts `tests/closure.py select` names for this diff, one BLAS thread each: green, apart from the lines below. They include `features.py`, `features_plan.py`, `features_model.py`, `entities.py`, `optimality.py`, `backtest.py`, `structure.py`, `config_flow_steps.py` and `card.mjs`. `tests/golden.py` was left out, as `tests/run.sh` skips it in drift mode, and `tests/stress.py`, which a pull request runs only when its own files change.
- `tests/harness_headers.py`: green in one run. A second run at the same time read 253 CPU seconds against a 240 second headroom on `sysid_estimator_frontier.py`, which this diff does not touch; the host was running three other suites.
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main`: with `OPENBLAS_CORETYPE=Haswell`, no unclaimed drift, no stale fixture, 57 scenarios, and the six claimed fixtures move, with 13 on the may-drift list. With `SkylakeX`, red on `capacity_tariff` and `valve_storage_small_tank` alone, as described above.
- `node tests/card_drift.mjs origin/main`: identical in all 50 states.
- `python3 tools/pr/ci_predict.py --base origin/main`: the 11 sites under `## Unpinned sites`, and no other red.
- The two mutation proofs below, at this head's line numbers.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<file:line> LINE_REVERT' --cmd '<block>'`, the block being `tools/audit/seat/features_block.py` from `def _f21_penalties` to `# The full-price floor made the two-zone`, with the prelude its `--emit-prelude` writes. Both re-run on this head.

- PROOF custom_components/heatpump_optimizer/optimizer.py:3914 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/optimizer.py:3896 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit

The evaluation budget of the gradient control (`tests/optimality.py`, `scipy_fd_control`), mutated by hand on the two-zone hot-water section, on the AVX2 setting of `## Red checks`: with `SCIPY_MAXFUN*(N+1)` put back to `SCIPY_MAXFUN`, the cap check fails with 15035 evaluations at the stop and the gradient check fails with it.

## Null control

The repaired gradient control still refuses a wrong gradient: with the batched gradient scaled by 1 + 1e-6 the cap check passes and "DHW-enabled batched-FD jac matches scipy's gradient path (two_zone=True)" fails.

With main's production code under this head's tests, the grid-draw, ceiling, valve and repeated-descent checks fail. The controls pass on both: nothing is charged at the bounds, a zone's pull stays quadratic, and an unpriced switch repeats nothing. A plan that never passes the ceiling keeps its objective bit for bit.

## Figures

- #4450, #4586, #4590 and #4570 before and after: the finders' harnesses on `r12pre/find/D17-k2`, `D12-k2`, `D9-k1` and `D14-k2`, run on main and on this production code. They are not in the tree. sha1: c_ceiling_pricing.py 96946d01d3ca229f2dc266f6aee61900485d2883, m4_valve.py a5e32083fc4a967dd778bd124ebc7c0fbb811f69, h_duty_b1.py ca17f636f95806dc43d4330425d19d82937fddfd, p4_dhw_cert.py bd643d96f18c70202eb8e90d530edbf51101daea.
  - planned overshoot at a price of -5: 0.623 to 0.285 K at comfort weight 1, 0.184 to 0.044 K at 5; flat-price null 0.000 on both
  - hold steps with no write entity: 96 to 0 per cycle; with one, 96 on both
  - multi-starts of a solve with a priced switch: 6 to 5 on seven of ten days, 6 to 4 on one, 6 to 2 on one, 2 on both for the last; unpriced days unchanged
  - hot-water days over the certificate's bar, of the finder's five: 2 to 1
- the refused cheaper descent, and its `--null`: `python3 dev/audit/harnesses/duty_switch_seeded_descent.py --days 5`
- the certificate and the one-zone away day: `python3 tests/optimality.py`
- the claimed fixtures: `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main`
- the flat-price tank oracle: `PYTHONPATH=tests/hastub:tests python3 tests/physics_metamorphic.py`, under `OPENBLAS_CORETYPE` Haswell, SkylakeX and Nehalem: 31 of 31 on each, on this head and with main's production code; `--verify-perturbations` detects 5 of 5
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: 333 of 333 on this head; on 574dcc80bc merged with main 1 of 333 fails, and that one is the summary line of the subprocess whose only failure was the oracle
- structure totals, all lower or level: `python3 tests/structure.py`
- Architecture score: dS +1.7199 on this head: `python3 tools/audit/archscore/score.py --diff origin/main HEAD`

## Unpinned sites

None of this PR's own. `OPENBLAS_CORETYPE=Haswell python3 tests/mutation_table.py --pin-killed --base 9f4fa043ef --jobs 3` at `1d8f7cf780` ends `PIN KILLED: 12 pinned, 0 left unpinned`. Its null control, a comment-only edit, survived every driver a kill is credited to. No test was added for any site. Line numbers are those of `1d8f7cf780`; on the merge each of the 12 mutants is killed again by the same driver: nine through `mutation_table.py --anchor`, the three `GUARD_OFF` ones by hand, the whole script on a tree holding the one edit, against the green runs under `## Head`.

- `custom_components/heatpump_optimizer/optimizer.py:258 BOOLOP`: pinned, killed by `tests/plan_view.py`
- `custom_components/heatpump_optimizer/optimizer.py:258 GUARD_OFF`: pinned, killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/optimizer.py:263 GUARD_OFF`: pinned, killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/optimizer.py:265 RETURN_DEL`: pinned, killed by `tests/plan_view.py`
- `custom_components/heatpump_optimizer/optimizer.py:365 RETURN_DEL`: pinned, killed by `tests/plan_view.py`
- `custom_components/heatpump_optimizer/optimizer.py:397 BOOLOP`: pinned, killed by `tests/typing_ruler.py`
- `custom_components/heatpump_optimizer/optimizer.py:397 GUARD_OFF`: pinned, killed by `tests/features.py`
- `custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL`: pinned, killed by `tests/plan_view.py`
- `custom_components/heatpump_optimizer/optimizer.py:3886 CLAMP_DROP*2`: pinned, killed by `tests/plan_view.py`
- `custom_components/heatpump_optimizer/optimizer.py:5310 RETURN_DEL`: pinned, killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:5615 CLAMP_DROP`: pinned, killed by `tests/features_model.py`

From the stack, not from this PR's own diff, and gone from it once #4845 and #4908 are on main:

- `custom_components/heatpump_optimizer/thermal_model.py:661 CLAMP_DROP`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/thermal_model.py:661 RETURN_DEL`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/thermal_model.py:2237 RETURN_DEL`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/thermal_model.py:2246 GUARD_OFF`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/thermal_model.py:2248 CLAMP_DROP*3`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/thermal_model.py:2248 RETURN_DEL`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/thermal_model.py:3697 GUARD_OFF`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:191 CLAMP_DROP`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:192 CLAMP_DROP`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:193 GUARD_OFF`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:195 CLAMP_DROP*2`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP*2`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:196 RETURN_DEL`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:355 RETURN_DEL`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:410 CLAMP_DROP`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:423 RETURN_DEL`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests
- `custom_components/heatpump_optimizer/valve_store.py:444 CLAMP_DROP*2`: #4845 or #4908; pinned by `mutation-autofix` on their pull requests

## Red checks

- `governance / wave-script` at da424242e6: not raised by this change. `fold_ledger` reported `UNRECORDED-BARRIER: N-instrument-locator`, which main gained with #4870 and repaired at 16244bd2e5 (#4904). This head's base predates the repair, so the check reads green once CI merges it with current main; on main `7e94959a` it passed. The cheaper detector is the same check on main; none beyond it is proposed.
- `tests / fast` 3/4 at da424242e6 (job 159147963999): `tests/env_drift.py`, two unclaimed fixtures, `capacity_tariff` and `valve_storage_small_tank`, on a runner whose BLAS kernel is SkylakeX. These are the two of the open question above, which now holds their cost and still awaits the owner. The cheaper detector is the same command under `OPENBLAS_CORETYPE=SkylakeX`.
- `tests / mutation` at da424242e6: the sites under `## Unpinned sites`, unpinned then and pinned on this head. `tests / mutation-autofix` at da424242e6 pushed no commit. `python3 tools/pr/ci_predict.py` lists each beforehand.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- `tests / mutation` at 9b6c9be995: 12 added mutants without a pin, on the 11 lines under `## Unpinned sites`. Both shards that would have pinned them (`pins/4871-9b6c9be9/1of2`, `2of2`) stopped as inconclusive: their baseline of `tests/features_model.py` was red on the flat-price tank oracle, with the subprocess summary line as the second failure. That oracle no longer depends on the solver's plan, so the baseline is green here. The 11 sites are pinned on this head. The cheaper detector ran: `python3 tools/pr/ci_predict.py` lists each site in under a minute. No further one is owed.
- `tests / briefs` at 9b6c9be995: `carry-4451.json` named a harness without a tag, so `brief_lint` could not resolve it. Repaired at 9813984fa6. The cheaper detector is the same command, `node tools/policy/brief_lint.mjs`, in seconds; none beyond it is proposed.

- `tests / fast` 4/4 at 574dcc80bc (job 158450438173): `tests/optimality.py`, 1 of 112, "DHW-enabled batched-FD jac matches scipy's gradient path (two_zone=True)". Repaired in the test; the batched gradient was right. L-BFGS-B stops at 15000 evaluations by default. The batched run spends one per gradient, the test's scipy control 97, so the control stops after 155 gradients. With this PR's firmer ceiling one descent takes 169. The control stopped it at iteration 23 with 15035 evaluations and objective 88.24201, the batched run converged at iteration 24 with 88.24194, and the schedules differed by at most 6.6e-5 kW. Every point, value and gradient before the stop is equal bit for bit. On main the longest descent takes 80 gradients. Every production call of the multi-start passes the batch, whose longest descent here takes 169 evaluations of the 15000. The control now has the batched run's budget, counted in gradients, and a new check per solve refuses a control that is cut. No tolerance changed.

  The box is an Intel Xeon with AVX-512, which executes all three kernels; numpy 2.5.5, scipy 1.18.1, one thread. The CI runner was an AMD EPYC 7763 without AVX-512, so `OPENBLAS_CORETYPE` alone does not reproduce it: numpy's and glibc's own dispatch must be held to AVX2 too. The check, two zones with hot water, one run per cell:

  | OpenBLAS kernel | numpy and glibc | main d46b45d398 | 8e1795104768 | 574dcc80bc |
  |---|---|---|---|---|
  | Haswell | AVX-512 | same | same | same |
  | SkylakeX | AVX-512 | same | same | same |
  | Nehalem | AVX-512 | same | same | same |
  | Haswell | AVX2 | same | **differs**, 43 steps, 6.6e-5 kW | **differs**, the same reading |
  | SkylakeX | AVX2 | same | same | not run |
  | Nehalem | AVX2 | same | same | not run |

  With the cap lifted, 8e1795104768 reads the same schedule on the failing setting. On this head the whole of `tests/optimality.py` passes, 116 of 116, on Haswell with AVX2 and on Haswell, SkylakeX and Nehalem with AVX-512. The AVX2 setting: `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" GLIBC_TUNABLES=glibc.cpu.hwcaps=-AVX512F,-AVX512VL,-AVX512BW,-AVX512DQ,-AVX512CD OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/optimality.py`.

  No cheaper detector exists: the check that went red is the one that sees it. The new cap check reads the same solves, so it adds no solve, and it names the cause.

## Forward-carry

- A combi store's plan can ship an avoidable hot-water shortfall, older than this PR and worse with its ceiling price in 4 of the 8 cells tabled under `## Head`. Carry: dismissed: R12-SEAM-solver-tank-credit holds it on the round-12 roster, which is not on main yet
- The two SkylakeX fixtures differ by starting point: from the other tree's plan the solver stops at once, 0 iterations, line search `ABNORMAL`. Carry: dismissed: R12-SEAM-solver-tank-credit holds it on the round-12 roster, which is not on main yet
- #4451's pull has to deliver the setback and hold the day. Carry: dismissed: lands in this diff as `dev/programme/carries/carry-4451.json`, control and remeasure included
- #4658's refill price without the slope across stores. Carry: dismissed: lands in this diff as `dev/programme/carries/carry-4658.json`, control and remeasure included
- The auxiliary price-tile and fuse solves of #4590, and the descents' own cost. Carry: dismissed: lands in this diff as `dev/programme/carries/carry-4590.json`, control and remeasure included
- D7-s2-06 after the barrier lands, and the four findings without a write-up. Carry: dismissed: the round-12 plan already lists all five as this group's carries, and this body names them as not built
- Refusing `smart_write` without a write entity in the options flow. Carry: dismissed: the approved design routes it to the round-12 config-validation group, and the hold is no longer planned either way

- The flat-price tank over-credit, held by `R12-NZONE-SOLVER`'s carry in the round-12 roster, which is not on main yet. Its half (a), a check that does not depend on the solver's basin, lands here. Its half (b) loses the question of why the platforms differ: the BLAS kernel decides whether main's descent leaves the holding plan. The product repair stays with that group: `_deferred_energy_cost` and `_terminal_cost` price tank heat at the COP of the charge ceiling. When it lands, both expected failures turn red and are promoted. The carry's sentence that #4871 leaves the oracle unchanged is wrong. The roster entry itself is not edited by this diff. Carry: dismissed: that group's entry in the round-12 roster already holds it, and this body states what changed about it

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


