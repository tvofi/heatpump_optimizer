The hybrid source sensor and the plan chart priced pump heat at two different COPs, so on a step they could name different cheaper sources (carry fa94e1a9 from #4297, roster group R11-OUTSIDE-HYBRID-SOURCE-P5). The sensor's `_cops_at_tank` re-ran the COP law at the planned tank temperature with ambient humidity, then applied the part-load derate. The chart divided the price by the solve's own `space_cop`, which is at the step's resolved humidity, reads the tank only behind a throttling valve, and has no derate.

Now both read one COP, `heat_price.space_heat_cops`: the solve's `space_cop` times `plan_partload`'s factor at the step's planned total draw. Why this one is physically right:
- **The COP law:** `space_cop` is the law the solve priced the plan at (`heat_price.space_cops` mirrors `_simulate_step_single`'s flow and humidity). A second evaluation re-derives a figure the solve already published, with different inputs (ambient humidity), and is a parallel mechanism.
- **The derate:** a step the plan runs buys its heat at `cop * partload_factor(P)` (`heat_per_cop_kw`). Leaving the derate out under-prices that heat by up to `d / (1 - d)` (R10-PARTLOAD-RESIDUE), which is why `cheaper_steps` already carried it. On a step the plan leaves off the draw is 0, so the factor is 1 and the price is the bare COP's. The old module note called that case "undefined"; it is not.

The sensor's second COP law, `_cops_at_tank`, is deleted, along with the `thermal_model` and `humidity_of` parameters that only it read (`_plan_metrics`, `view_from_parts`, `coordinator_payload`).

Hot water keeps the bare `dhw_cop` in the chart. Its planner derates at its own draw level (`dhw_charges`, `heat_per_cop_kw(params, level)`), not at the total draw, so derating it here would be a separate pricing decision: see Forward-carry.

Alternatives considered, and why each lost:
- **Make the chart call the sensor's tank law.** It keeps two evaluations of one law, and it publishes a COP the solve never priced at (ambient humidity).
- **Keep the derate on the sensor only.** It leaves the disagreement this carry names in place whenever `cop_partload_derate > 0`.
- **Drop the derate from both.** It reverts R10-PARTLOAD-RESIDUE's under-pricing fix on `cheaper_steps`.

Leaves #4001 open: the roster lists further R11-OUTSIDE-HYBRID-SOURCE parts against it.

## Head

`84f05ed56942a4d626ae531bb23a01d29d51e41f` adds one repair commit to `7f2fb81fcfd5f6461b08281472fe2dc09d6d097c`, measured here against merge base `9700a28d8b56671e0ee926c029df3eb1c675c69c` (origin/main at the run: `1a50e099de`, 2026-12-17 UTC):
- `dev/programme/carries/carry-4001.json`: each carry's `control` now ends with the command that re-establishes it (entry 0: a `python3 -c` over `heat_price.space_cops` and `compute_cop` for valve modes manual and none; entry 1: three `grep -n` lines over `dhw_charges.py`, `coordinator.py` and `const.py`). This repairs `tests / briefs`.
- `tests/features_model.py`: the P5 D12 matrix comment's 59-word sentence is split into four sentences, with the same facts. This repairs the comment ratchet in `tests / fast (3.14, 3/4)`.

`7f2fb81fcfd5f6461b08281472fe2dc09d6d097c` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4330.md`. The authored code head is `d3cab7cf81125f8d563845c832702e658d41b46c`.

`51e9817d0ca3a3233779a5f3f87a61c1c05cfd99` merges origin/main `9700a28d8b` into the authored code head `d3cab7cf81125f8d563845c832702e658d41b46c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

d3cab7cf81125f8d563845c832702e658d41b46c: measured here, cut from origin/main 2d8a4d093dd1c80de57d256f61254b739e57fd56 (main's tip at the cut, 2026-12-17 UTC).

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff 2d8a4d093dd1c80de57d256f61254b739e57fd56...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:4941 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` printed:
  `PROOF custom_components/heatpump_optimizer/coordinator.py:4941 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  The revert puts the chart back on the bare `space_cop`. Step 0 then reads 0.147 on the chart and 0.173 on the sensor.
- Signature plumbing: these lines remove the `thermal_model` and `humidity_of` parameters and the `_cops_at_tank` call. Reverting any one alone breaks the call contract between `_plan_metrics`, `view_from_parts`, `coordinator_payload` and the coordinator (TypeError or NameError), so the hybrid checks go red. It does not restore a working second COP law. Same command as above:
  `PROOF custom_components/heatpump_optimizer/coordinator.py:8061 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:428 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:430 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:436 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:468 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:482 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:483 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:521 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:531 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- Hand mutant A sets the sensor to the bare COP (`hybrid_source.py`, `_plan_metrics`: `cops = list(result.space_cop or ())`). Hand mutant B drops the derate from `heat_price.space_heat_cops` (`return list(result.space_cop or ())`). Each turns two checks red in `tests/features_model.py`, the P5 agreement check and the D12 P5 matrix: `2 of 232 FEATURE CHECKS (MODEL SEAM) FAILED`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 1 pinned, 0 left unpinned` (heat_price.py `space_heat_cops` RETURN_DEL, killed by tests/plan_view.py).
- The four `killed_by` records of the deleted `_cops_at_tank` are removed. `mutation_table.py` refused them as naming no site the inventory generates.

## Null control

- **The failing test, at base:** the new P5 check in `tests/features_model.py` was committed before the fix. At 2d8a4d093d it read `1 of 231 FEATURE CHECKS (MODEL SEAM) FAILED`, with chart rows `[(0.147, 0.16), (0.468, 0.16), (0.118, 0.16), (0.653, 0.16)]` against sensor `[0.173, 0.55, 0.118, 0.653]`. At head, `ALL 232 FEATURE CHECKS (MODEL SEAM) PASSED`.
- **Step 2, an off step:** it agrees at both ends (0.118 against 0.118), because its factor is 1 by construction. This is the check's own null control.
- **Default derate:** `DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE` is 0.0 (`const.py`). At that value every factor is exactly 1.0, so an install that does not set `heat_pump_cop_partload_derate` keeps its chart heat price unchanged. The D12 matrix checks the chart against the bare `heat_prices(space_cop)` at derate 0.
- **Goldens:** `python3 tests/env_drift.py origin/main` (head against merge base) passed in the scoped gate. `tests/golden` holds no fixture containing `heat_price` or `pump_heat_cost`.

D12 combination matrix (the `D12 P5 matrix` check in `tests/features_model.py`). Axes reached: mixing-valve mode × part-load derate × cooling. Each of the 16 rows is driven through `view_from_parts` and the chart's `heat_prices(space_heat_cops(...))`:

| valve mode | derate | cooling | behaviour checked |
|---|---|---|---|
| manual, smart_read, smart_write (throttling) | 0, 0.2 | off | sensor `pump_heat_cost` == chart heat price; at 0, chart == bare `space_cop` price |
| manual, smart_read, smart_write | 0, 0.2 | on | both sides price nothing (all None) |
| none (no-valve layout) | 0, 0.2 | off/on | sensor refused (`hybrid_needs_valve`), publishes no pump cost; chart priced at the curve-flow `space_cop` |

Axes not reached:
- **Buffer:** a hybrid source is refused without the single-tank valve layout.
- **DHW:** the hot-water series is unchanged; see Forward-carry.
- **Emitters, zones, optional sensors:** the change reads only the published plan.

## Figures

- `env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 232 FEATURE CHECKS (MODEL SEAM) PASSED` at head. At base with the new test only: `1 of 231 ... FAILED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 2d8a4d093dd1c80de57d256f61254b739e57fd56`: `Architecture score: dS +0.0000 NULL`.
- Seams pricing pump heat per plan step, enumerated by `grep -rn "compute_cop\|space_cop\|derated_cops" custom_components/heatpump_optimizer/{hybrid_source,heat_price,wood_fuel,coordinator}.py`:
  - hybrid sensor: closed here.
  - chart space series: closed here.
  - chart DHW series: carried.
  - `wood_fuel_from_parts` (`_cops(result.outdoor_temps, compute_cop)`, with no flow, no humidity and no tank): carried.

- Repair delta at `84f05ed569`. Each of these commands was run at this head:
  - `env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 232 FEATURE CHECKS (MODEL SEAM) PASSED`
  - `env PYTHONPATH=tests/hastub python3 tests/entities.py` (it reads the carry file): `ALL 3118 ENTITY CHECKS PASSED`
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
  - `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (`0 new unpinned site(s) against 9700a28d8b`)
  - Carry 0's control command reproduces its figures. `manual` prints `[2.7125, 2.625, 2.5375, 2.4499999999999997]` against `[2.7125, 2.5659924612139444, 2.5375, 2.4499999999999997]`. The null control, `none`, prints the same list on both sides.

## Red checks

Owed set: `python3 tools/audit/seat/merge_train.py owed-reds`, run at this head.
- `tests / briefs` (owed): caused by this PR. Its carry file named no harness or command in either `control`. Repaired at `84f05ed569`: `node tools/policy/brief_lint.mjs` printed `TOTAL: 2 error(s) across 44 file(s)` at 7f2fb81fcf and `TOTAL: 0 error(s) across 44 file(s)` at this head, with `carry-4001.json -- 0 error(s)`. The ERROR lines still printed come from the linter's self-test fixtures and the W1 groups; they are identical at both heads and are not counted in TOTAL. Cheaper detector: none is needed. `brief_lint.mjs` is the gate that ran, and running it before the push was the existing step this PR's earlier seat skipped (process state (b), no new countermeasure).
- `tests / fast (3.14)` (owed; the 3/4 shard): caused by this PR. The comment ratchet in `tests/doc_claims.py` refused one sentence over 40 words in `tests/features_model.py`. Repaired: at this head `python3 tests/doc_claims.py` prints `ok   no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)`. Cheaper detector: `tests/doc_claims.py`, already in the PR's scope, run locally in about a minute. This is the same state (b).
- `gate`: an aggregate of the two above, and not in the owed set.
- `tests / nightly-status`: not in the owed set, so no answer is owed.

## Unpinned sites

none

## Forward-carry

- `wood_fuel_from_parts` prices pump heat against firewood at `compute_cop(outdoor)`, with no flow temperature and no humidity, instead of the solve's `space_cop`. It is the same class as this carry: two readers of one plan step disagreeing on the pump's COP. The fix: route it through `heat_price.space_heat_cops`, then re-measure the wood goldens. Measured with a null control: dev/programme/carries/carry-4001.json, first entry. Carry: #4001
- The chart's hot-water heat price stays at the bare `dhw_cop`. Whether it takes the planner's own-level derate or the total-draw factor is a pricing decision for the hot-water seam. Lands in dev/programme/carries/carry-4001.json, second entry. Carry: #4001

## Friction

- gate-scoping: cost: `./tests/derive_closures.sh --single tests/entities.py` did not finish inside the session's 30-minute background-task cap, so `tests/closures.json` gained `dev/programme/carries/carry-4001.json` under `tests/entities.py` by hand, the path its `git ls-files dev/programme/carries/` read lists; closures-autofix re-derives it on the pull request. Carry: dismissed: closures-autofix covers the repair and the cost is this environment's task cap

- gate-scoping: cost: prepr ran scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`), as the owner ruling of 2026-12-05 requires; closures-autofix covers the closures step on the pull request. Carry: dismissed: the owner's ruling, covered by closures-autofix

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

