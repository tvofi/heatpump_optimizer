The hybrid source sensor and the plan chart priced pump heat at two different COPs, so on a step they could name different cheaper sources (carry fa94e1a9 from #4297, roster group R11-OUTSIDE-HYBRID-SOURCE-P5). The sensor's `_cops_at_tank` re-ran the COP law at the planned tank temperature with ambient humidity, then applied the part-load derate. The chart divided the price by the solve's own `space_cop`, which is at the step's resolved humidity, reads the tank only behind a throttling valve, and has no derate.

Now both read one COP, `heat_price.space_heat_cops`: the solve's `space_cop` times `thermal_model.partload_factor` at the step's planned **space** draw (`power_schedule`). Why this one is physically right:
- **The COP law:** `space_cop` is the law the solve priced the plan at (`heat_price.space_cops` mirrors `_simulate_step_single`'s flow and humidity). A second evaluation re-derives a figure the solve already published, with different inputs (ambient humidity), and is a parallel mechanism.
- **The derate:** a step the plan runs buys its space heat at `cop * partload_factor(P_space)`. The solve's simulation derates space heat at the space draw alone (`thermal_model.simulate_trajectory_with_dhw` passes `space_power_schedule[i]` to `simulate_step`, whose pump heat is `cop * heat_per_cop_kw(params, electrical_power)`), and hot water at its own draw (`extend_dhw_temps`, `heat_per_cop_kw(dhw_power_schedule)`; `dhw_charges` at its level). Leaving the derate out under-prices that heat by up to `d / (1 - d)` (R10-PARTLOAD-RESIDUE), which is why `cheaper_steps` already carried it. A step with no space draw keeps factor 1, whatever hot water draws on it.

The sensor's second COP law, `_cops_at_tank`, is deleted, along with the `thermal_model` and `humidity_of` parameters that only it read (`_plan_metrics`, `view_from_parts`, `coordinator_payload`).

Behaviour change on the sensor at `heat_pump_cop_partload_derate > 0` with hot water planned: before this PR it derated at the step's total draw (`wood_fuel.plan_partload`, space plus hot water); now at the space draw, as the simulation does. At the default derate (0) nothing moves.

Hot water keeps the bare `dhw_cop` in the chart. Derating it at its own draw is a separate pricing decision: see Forward-carry.

Alternatives considered, and why each lost:
- **Derate the space price at the total draw (`plan_partload`).** This PR's previous head did. The chart's space price then moves with the hot-water draw, on a step where space heating is off too (0.118 to 0.131 with 3 kW of hot water, see Figures), a COP the simulation never buys space heat at.
- **Make the chart call the sensor's tank law.** It keeps two evaluations of one law, and it publishes a COP the solve never priced at (ambient humidity).
- **Keep the derate on the sensor only.** It leaves the disagreement this carry names in place whenever `cop_partload_derate > 0`.
- **Drop the derate from both.** It reverts R10-PARTLOAD-RESIDUE's under-pricing fix on `cheaper_steps`.

Leaves #4001 open: the roster lists further R11-OUTSIDE-HYBRID-SOURCE parts against it.

## Head

`fb7d5ab75d9eaeec825585fe423187606cd17263`, five commits on `fbc3452a6167e928f2cf585b6e996ff7c31d3320` answering the review `probe/rev-4330-077db7c8` (blocked, class-open: axis d12, DHW draw on a derated step). Repairs:

- f0adcf7e82, test first: the check `D12 P5 DHW axis` in `tests/features_model.py` drives the coordinator's `_build_data_dict` at derate 0 and 0.2, hot water off and 3 kW on step 1 (space on, 1.4 kW) and step 2 (space off). It pins the chart's `heat_price` and the sensor's `pump_heat_cost` by value: `[0.173, 0.477, 0.118, 0.653]` at 0.2, `[0.147, 0.468, 0.118, 0.653]` at 0. At fbc3452a it read `1 of 233 FEATURE CHECKS (MODEL SEAM) FAILED`, the one failing row being derate 0.2 with hot water: `([0.173, 0.563, 0.131, 0.653], [0.173, 0.563, 0.131, 0.653])`.
- 46f6c16467, fix: `heat_price.space_heat_cops` derates `space_cop` at `partload_at(thermal_params, power_schedule[i])`, no longer `wood_fuel.plan_partload`'s total draw; the module note now says so. `plan_partload` stays for `wood_fuel_from_parts`, whose routing through `space_heat_cops` is carry-4001's first entry.
- 82db728d12: `dev/programme/carries/carry-4001.json` second entry corrected. Its control said the chart's space price is derated at the total draw, which this head makes false. Its brief now asks for the hot-water price at the hot-water draw.
- b2a9509db9: two sentences split under the 40-word comment ratchet (`tests/doc_claims.py` had refused them: `long units 0 -> 1` in `heat_price.py` and `tests/features_model.py`); the RETURN_DEL pin on the replaced `space_heat_cops` line is dropped, which `mutation_table.py` refused as naming no generated site.
- fb7d5ab75d: `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 2 pinned, 0 left unpinned`: `heat_price.py:91 GUARD_OFF` killed by `tests/features_model.py`, `heat_price.py:93 RETURN_DEL` killed by `tests/plan_view.py`. Its null control, a comment-only edit at `heat_price.py:30`, survived every driver in play.
- The review's finding (M4, squared factor surviving) is killed by the new check's value pin; see Mutation proof.

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff 99d5cea938fce3eb7836ee9f6c272274def7d642...HEAD --spec mutants.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, at 46f6c16467. The spec's three mutants on `heat_price.space_heat_cops` are: the fix's own revert (the factor at `power_schedule + dhw_power_schedule`, the previous head's semantics), the review's M4 (factor squared), and the guard forced (`if True: return cops`, no derate). It printed:
  `PROOF FIX_REVERT_total_draw: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF M4_squared_factor: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  `PROOF NO_DERATE: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  The revert fails `D12 P5 DHW axis` on the derate 0.2, hot-water row: step 1 reads 0.563 for 0.477 and step 2 0.131 for 0.118. M4 fails step 0, 0.204 for 0.173.
- Kept as measured at 08511a7844, whose line numbers this head keeps (its commits change no line of `coordinator.py` or `hybrid_source.py`): `python3 tools/audit/seat/mutant_run.py --probe --diff 99d5cea938fce3eb7836ee9f6c272274def7d642...HEAD` with one `--mutant '<site> LINE_REVERT'` per site `vacuous_probe.py` rule C lists, `--cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, rc 0:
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
- The four `killed_by` records of the deleted `_cops_at_tank` are removed: `mutation_table.py` refused them as naming no site the inventory generates.
- Round-note probe at fb7d5ab75d, `python3 vacuous_probe.py --repo . --head HEAD --base 99d5cea938fce3eb7836ee9f6c272274def7d642 --body BODY.md` (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (10 line revert(s), 0 hand-owed)`. Control: the same run on a draft of this body that listed those 10 sites without their PROOF lines printed `VACUOUS-PROBE: FAIL -- ... C 10`.

## Null control

- **The failing test, at base:** `D12 P5 DHW axis` was committed before the fix (f0adcf7e82). It read `1 of 233 ... FAILED` at fbc3452a's production code and `ALL 233 FEATURE CHECKS (MODEL SEAM) PASSED` at the head.
- **Hot water off:** the derate 0.2, no-hot-water row read `[0.173, 0.477, 0.118, 0.653]` at both ends, so the fix moves only rows where hot water draws.
- **Default derate:** `DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE` is 0.0 (`const.py`). At derate 0 both hot-water rows read the bare price `[0.147, 0.468, 0.118, 0.653]` at both ends.
- **Goldens:** `tests/golden` holds no fixture containing `heat_price` or `pump_heat_cost`, and this head's production diff is `heat_price.py` alone (`git diff --stat fbc3452a6167e928f2cf585b6e996ff7c31d3320 HEAD -- custom_components/`). `tests/env_drift.py`, run as a driver baseline by `mutation_table.py --pin-killed` on this head's tree, read `rc=0 failed=0`.

D12 combination matrix. Axes reached: mixing-valve mode × part-load derate × cooling (the `D12 P5 matrix` check, 16 rows through `view_from_parts` and the chart's `heat_prices(space_heat_cops(...))`), and hot water × derate (the `D12 P5 DHW axis` check, 4 rows through the coordinator's `_build_data_dict`):

| valve mode | derate | cooling | hot water | behaviour checked |
|---|---|---|---|---|
| manual, smart_read, smart_write (throttling) | 0, 0.2 | off | none | sensor `pump_heat_cost` == chart heat price; at 0, chart == bare `space_cop` price |
| manual, smart_read, smart_write | 0, 0.2 | on | none | both sides price nothing (all None) |
| none (no-valve layout) | 0, 0.2 | off/on | none | sensor refused (`hybrid_needs_valve`), publishes no pump cost; chart priced at the curve-flow `space_cop` |
| manual | 0.2 | off | none | chart and sensor both `[0.173, 0.477, 0.118, 0.653]` |
| manual | 0.2 | off | 3 kW on step 1 (space on) and step 2 (space off) | chart and sensor both `[0.173, 0.477, 0.118, 0.653]`: unchanged by the hot-water draw |
| manual | 0 | off | none, and 3 kW on steps 1 and 2 | chart and sensor both bare `[0.147, 0.468, 0.118, 0.653]` (null control) |

Axes not reached:
- **Buffer:** a hybrid source is refused without the single-tank valve layout.
- **DHW, the chart's hot-water series:** unchanged at the bare `dhw_cop`; see Forward-carry. The hot-water draw's effect on the space series is the DHW row above.
- **Emitters, zones, optional sensors:** the change reads only the published plan.

## Figures

- `env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 233 FEATURE CHECKS (MODEL SEAM) PASSED` at head; `1 of 233 ... FAILED` with the fix commit absent (f0adcf7e82).
- `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` at 82db728d12: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- The review's harness, `$EXPORT/dhw_probe.py` (sha1 6211dce0a69e61b281842b706924db8c909e9709; `$EXPORT` is the `ev` directory of the verdict ref `probe/rev-4330-077db7c8`), run with `PYTHONPATH=<tree>/custom_components:<tree>/tests/hastub python3 -s $EXPORT/dhw_probe.py`, the row derate 0.2, hot water `[0, 0, 3, 0]`:
  - fbc3452a: `space_heat_cops=[2.3056, 2.5147, 2.2837, 2.45] chart=[0.173, 0.477, 0.131, 0.653]` (the defect: step 2, space off, moves with the hot-water draw).
  - 46f6c16467: `space_heat_cops=[2.3056, 2.5147, 2.5375, 2.45] chart=[0.173, 0.477, 0.118, 0.653]`, identical to its no-hot-water row.
  - Null control: the probe's derate-0 rows read `[0.147, 0.468, 0.118, 0.653]` with and without hot water at both ends.
- Seams applying a part-load factor to a plan step's pump heat, enumerated by `grep -rn "plan_partload\|space_heat_cops\|partload_factor" custom_components/heatpump_optimizer/{heat_price,hybrid_source,wood_fuel,coordinator}.py`:
  - `heat_price.space_heat_cops` (chart space series and hybrid sensor): space draw, closed here.
  - `wood_fuel.wood_fuel_from_parts` via `plan_partload` (total draw, and `compute_cop(outdoor)`): carried, carry-4001 first entry.
  - chart hot-water series: bare `dhw_cop`, carried, carry-4001 second entry.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` at 46f6c16467.
- `node tools/policy/brief_lint.mjs` at 82db728d12: `TOTAL: 0 error(s) across 44 file(s)`.
- `python3 tools/audit/archscore/score.py --diff fbc3452a6167e928f2cf585b6e996ff7c31d3320` at 82db728d12: `Architecture score: dS +0.0000 NULL`.
- **CPU reds** (measured at ad0a2e21, kept as measured; this head adds no call per cycle, it replaces `plan_partload` with one list comprehension over the same schedule): `tests/replay.py --fixture tests/replay/synthetic-dhw-only.json` cost cpu_ratio, head 2.5628, 2.5865, 2.5194, 2.4857 against base 2.4046, 2.5326, 2.5495, 2.5975, 2.4269, inside the base's own 2.405-2.598 band (null control: base against base); `tests/stress.py` whole sweep head 66.24x, 65.36x, 66.42x against base 66.25x, 65.10x, 66.92x, each under its 68.54x budget.

## Red checks

- `tests / briefs`: red at 7f2fb81fcfd5f6461b08281472fe2dc09d6d097c (job 154309199510), green at ad0a2e21 (job 154371670490). Caused by this PR: `dev/programme/carries/carry-4001.json` carries 0 and 1 named no command re-establishing their control; 84f05ed569 repaired them. Cheaper detector: `brief_lint.mjs`, which `tools/pr/prepr.sh` runs only in its code-keyed steps, which the scoped-prepr ruling (`PREPR_SKIP_CODE=1`) drops. Process state (c). No countermeasure built: moving it changes `prepr.sh` and the scoped-prepr ruling, outside this PR's diff.
- `tests / replay` and the cloud-CI `tests/stress.py` sweep: neither is in `merge_train.py owed-reds`; both read inside the base-vs-base noise band (Figures, "CPU reds").

## Unpinned sites

none

## Forward-carry

- `wood_fuel_from_parts` prices pump heat against firewood at `compute_cop(outdoor)`, with no flow temperature and no humidity, and derates it at the total draw (`plan_partload`), instead of the solve's `space_cop` at the space draw. It is the same class as this carry: two readers of one plan step disagreeing on the pump's COP. The fix: route it through `heat_price.space_heat_cops`, then re-measure the wood goldens. Measured with a null control: dev/programme/carries/carry-4001.json, first entry. Carry: #4001
- The chart's hot-water heat price stays at the bare `dhw_cop`. The simulation and `dhw_charges` derate hot-water heat at the hot-water draw alone, as `space_heat_cops` now does for space heat at the space draw; derating `dhw_cop` there is the hot-water seam's change. Lands in dev/programme/carries/carry-4001.json, second entry, corrected at this head. Carry: #4001

## Friction

- gate-scoping: cost: `./tests/derive_closures.sh --single tests/entities.py` did not finish inside the session's 30-minute background-task cap, so `tests/closures.json` gained `dev/programme/carries/carry-4001.json` under `tests/entities.py` by hand, the path its `git ls-files dev/programme/carries/` read lists; closures-autofix re-derives it on the pull request. Carry: dismissed: closures-autofix covers the repair and the cost is this environment's task cap
- fixer: contradiction: the seat's brief names two topics: its output section and seat key `r11-hybrid-p5-4330-d12`, its per-PR task `r11-outside-hybrid-source-p5-4330-d12`. This return uses the output section's, the refs the stop channel names. Carry: dismissed: one return, refs under the output section's topic

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
