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

`08511a7844cd699bdae347480d74df99c1694568` is this PR's head: a merge of origin/main `99d5cea938fce3eb7836ee9f6c272274def7d642` (2026-12-17T21:07:46Z, past v10.4.16: #4298 scenario savings, #4326) into ad0a2e212725ffdc7de9e5e3563f1243baa216a4. Repairs at this head:

- `git merge-tree --write-tree origin/main ad0a2e21` conflicted in `tests/entities.py` alone, in the `_egb3_resolve` map. Resolved as a union: main's `scenario_offer.grid_view_bundle(...)` entry kept, and this PR's `hybrid_source.coordinator_payload(...)` key kept in its PR form (no `thermal_model=` argument), the form the merged `coordinator.py` calls (856a375043 removed that argument). Union proof (rule: every non-blank line either side added to `tests/entities.py` since `git merge-base ad0a2e21 origin/main` is a line of the merged file): main's 376 added lines, 0 missing; this PR's 1 added line, 0 missing. Null control: the same check against ad0a2e21's own `tests/entities.py` reports 319 of main's 376 lines missing.
- No other file conflicted; `hybrid_source.py`, `coordinator.py` and `tests/closures.json` auto-merged.
- At this head: `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 3135 ENTITY CHECKS PASSED` (rc 0); `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (rc 0); `python3 tests/features_model.py` prints `ALL 232 FEATURE CHECKS (MODEL SEAM) PASSED` (rc 0); `GOLDEN_MODE=drift python3 tests/golden.py` prints `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`; `python3 tests/doc_claims.py` prints `ALL 473 checks PASSED`; scoped `tools/pr/prepr.sh` (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) rc 0.

The perf-repair evidence below was measured at ad0a2e21 and is kept as measured: the merge changes no production line of this PR's own diff.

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
- Re-taken at the merged head 08511a7844 (line numbers moved with main): `python3 tools/audit/seat/mutant_run.py --probe --diff 99d5cea938fce3eb7836ee9f6c272274def7d642...HEAD` with one `--mutant '<site> LINE_REVERT'` per site `vacuous_probe.py` rule C lists (10 sites, 10 lines), `--cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, rc 0:
  `PROOF custom_components/heatpump_optimizer/coordinator.py:4935 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/coordinator.py:8048 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:446 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:448 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:454 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:486 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:500 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:501 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:539 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/hybrid_source.py:549 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- At this head `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`.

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

- **CPU reds** (the repair task's measurement, one 4-core Linux box, `cloud-setup.sh --check` OK, merge base 9700a28d8b56671e0ee926c029df3eb1c675c69c against head ad0a2e21, each in its own worktree, runs alternating):
  - `PYTHONPATH=tests/hastub python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json`, `cost` cpu_ratio. Head: 2.5628, 2.5865, 2.5194, 2.4857 (mean 2.539). Base: 2.4046, 2.5326, 2.5495, 2.5975, 2.4269 (mean 2.502). The base's own spread is 2.405-2.598, 8 %. The head falls inside it (null control: base against base). A head cost the diff added would read above the band's 2.598 on every run, and none does. CI's single read, 2.425 at ref class 31, is below both local means, and the base read 2.405 on this box.
  - `python3 tests/gate_lock.py auto-lease --label fixer-perf-1217 -- python3 tests/stress.py`, the line `whole sweep: <solver s> ... = <ratio>x`. Base: 66.25x, 65.10x, 66.92x (spread 1.82x). Head: 66.24x, 65.36x, 66.42x, inside the base band (null control: base against base). Every run passes its 68.54x budget. Cloud CI read 70.13x at this head. It read under budget at 7f2fb81f, whose production code is identical: `git diff --stat 7f2fb81fcf ad0a2e2127 -- custom_components/` prints nothing, and the same command against the merge base prints the three changed modules.
  - Mechanism bound: the diff adds one call per coordinator cycle, `heat_price.space_heat_cops` in `_build_plan_views`. Timed with `timeit` at n=192 steps it costs 273.6 µs; the base expression it replaces, `list(space_cop)`, costs 0.3 µs. A replay cycle costs about 2.5 x 23 ms ≈ 58 ms of CPU, so the added call is about 0.5 % of it, against an 8 % noise band. The diff touches no solver code, and `stress.py`'s sweep counts solver CPU only.
  - Conclusion: inside the noise band. Per the repair task's step 3, no code changes.

## Red checks

- `tests / briefs`: red at 7f2fb81fcfd5f6461b08281472fe2dc09d6d097c (job 154309199510), green at this head ad0a2e21 (job 154371670490). Caused by this PR: `dev/programme/carries/carry-4001.json` carries 0 and 1 named no command re-establishing their control (`brief_lint.mjs`: `TOTAL: 2 error(s) across 44 file(s)`); 84f05ed569 repaired them, and `node tools/policy/brief_lint.mjs` at this head prints `TOTAL: 0 error(s) across 44 file(s)` (control: the same command with 7f2fb81f's `carry-4001.json` checked out prints the 2 errors). Cheaper detector: that same `brief_lint.mjs`, which `tools/pr/prepr.sh` already runs, but in its code-keyed steps, which the owner's scoped-prepr ruling (`PREPR_SKIP_CODE=1`) drops. Standing cost: one `brief_lint.mjs` run, 181 s on this 4-core box while it shared the CPU with `tests/stress.py`. Process state (c): the scoped prepr was followed, and it skips the one step that reads carry files. No countermeasure is built in this repair pass: the detector exists, and moving it out of the code-keyed set changes `prepr.sh` and the scoped-prepr ruling, both outside this PR's diff.
- `tests / replay` (synthetic-dhw-only `cycle_cost` cpu_ratio 2.425 > 2.274) and the cloud-CI `tests/stress.py` sweep (70.13x > 68.54x): neither is in `merge_train.py owed-reds`. Both read inside the base-vs-base noise band; see Figures, "CPU reds".

## Unpinned sites

none

## Forward-carry

- `wood_fuel_from_parts` prices pump heat against firewood at `compute_cop(outdoor)`, with no flow temperature and no humidity, instead of the solve's `space_cop`. It is the same class as this carry: two readers of one plan step disagreeing on the pump's COP. The fix: route it through `heat_price.space_heat_cops`, then re-measure the wood goldens. Measured with a null control: dev/programme/carries/carry-4001.json, first entry. Carry: #4001
- The chart's hot-water heat price stays at the bare `dhw_cop`. Whether it takes the planner's own-level derate or the total-draw factor is a pricing decision for the hot-water seam. Lands in dev/programme/carries/carry-4001.json, second entry. Carry: #4001

## Friction

- gate-scoping: cost: `./tests/derive_closures.sh --single tests/entities.py` did not finish inside the session's 30-minute background-task cap, so `tests/closures.json` gained `dev/programme/carries/carry-4001.json` under `tests/entities.py` by hand, the path its `git ls-files dev/programme/carries/` read lists; closures-autofix re-derives it on the pull request. Carry: dismissed: closures-autofix covers the repair and the cost is this environment's task cap

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

