R11-SEAM-combi-split (design/R11-SEAM-combi-split at b9e4af77c6, `Design review: approve` 664ab53e91). Carry 0, R11-INTAKE-R10-RESIDUE item 5a1ba9c2 (the one-channel recount, legitimate only if the separate tank and the combi zero-round row stay bitwise and savings does not move), is built here: both conditions hold at the base and at this head (`## Null control`), and the sentence it makes false goes with it. On a combi store the three hot-water figures counted what the pump spent in hot-water mode, which includes the space heat the store hands the space side. `heat_energy.py` now owns the recount: `combi_dhw_fraction` (the tap's kWh over the tap's plus the space heat drawn from the store, over the flux exchange's settled series; `None` with no series or no outflow) and `recount_dhw` (identity on `None`). The forecast (`DhwPlanner._baseline_dhw_economics`) and the settlement (`_accumulate_energy`'s hot-water energy, cost and ledger `dhw`/`space` lines) call it; the optimizer records the fraction inside `_combi_flux_exchange`'s `build` and carries it on `OptimizationResult.combi_dhw_fraction`, the current action and the pending snapshot. `predicted_cost`, `baseline_cost`, savings, every total and the T6 `reason:*` partition never read it.

Departures from the note, each the same value by a shorter route: the solve records the fraction, computed in `build` from the same draws and series, rather than the series and a later recompute (one attribute, reset at each solve's first hot-water build). The tests are not in tests/features.py's R10-COMBI-TANK-STORE block: tests/features.py is frozen (R11-OWNER-FEATURES-SPLIT), and both recount spans home to `inputs` by `dev/audit/harnesses/features_freeze.py`'s module table, so they open the inputs seam script, tests/features_inputs.py (see `## Raise justification`). Review note cs1: the recount reads the settled series, the one the committed build is judged against, and so leaves the exchange's last lines to design/R11-DHW-CANDIDATE-STAGE; on the harness day the shipped plan's own flux gives the identical fraction (both `0.1240362561992311`). Review note sm1: `split_method` now names the mode dwell and the combi count by use; the space accumulators state it there and publish no `dhw_split` (the Carry 10 absence pin stands).

## Head

`36ee0cea991a23477d29149002a3c5c3b83b78c6` (CI's merge of origin/main 2bccf085c19e7ea56403f848fe6a77a41edd8a39 into `887e574133e4d53f24e42fbf95b7eb3ef7fadc9f`, measured 2026-12-03T11:54Z) merges the authored code head `2b515b26aa12f0694626518351f5ea4ed346e637`; this handoff adds no code to it.

2b515b26aa12f0694626518351f5ea4ed346e637, merge base 49776afc431c21412fd5b591fce373f41abda54c (origin/main at 2026-12-03T07:07:13Z; origin/main merged in at df3794d76d and again at fb3d47c39d, because the predictor read the head as not merging into 49776afc43 without this clone's ledger merge drivers, branch cut from 6aee1e5b9277ca4291223fa50a1e3fd9221d8072). This head answers `Fix review: blocked df3794d76d` (mutation-survivor), its delta since df3794d76d being b1c98e12c8, 471b963164, aa73002c1d, e580f8e663 and e6d60c2a5b:

- M6 and M7 at `_combi_flux_exchange`'s `build` (the line recording the solve's fraction): the new check "combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed" captures every `tank_exo_kw` the solve hands `_dhw_build` and the draws `_combi_flux_exchange` receives, and requires the published fraction to equal `heat_energy.combi_dhw_fraction` over the last one, bitwise, computed outside `build`. Its own precondition: at least two builds, and the first round's series and the sign-flipped settled series each give another fraction (0.20023961466080564 and 0.44808313239727143 against the settled 0.1240362561992311), so neither mutant can pass it by coincidence.
- The exchange-failure reset: `_co_optimize`'s `except Exception` now sets `self._combi_dhw_fraction = None`, since the plan it returns is the pre-exchange one. Pinned by "combi recount: a co-optimization pass that raises after a build publishes no fraction", which makes `_dhw_build` raise at the second exchange build, after `build` has recorded that round's fraction.

The harness, tests/features_inputs.py (15 checks), tests/structure.py, `tests/env_drift.py --claims-only` and the architecture score were re-run on the merged tree at this head: every figure below reads the same, the harness's RESULT lines identical to e6d60c2a5b's but for `solve_s`.

## Mutation proof

Twenty-five hand mutants, judged by `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` (a mutant counts as surviving only on the script's own `ALL 15 FEATURE CHECKS (inputs) PASSED`; the sixteen before df3794d76d were judged against its then 12 checks on a `git archive HEAD` copy, the nine below applied in place at this head and restored). All KILLED, each by the check named:

- M6, `combi_dhw_fraction(draw_rates, -space_net, h.dt)` in `build`: "combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed" red, `published=0.44808313239727143 settled=0.1240362561992311`
- M7, `build` recording only while the fraction is still `None` (the first round's series kept): the same check red, `published=0.21435977351944968 settled=0.1240362561992311`
- `get_current_action`'s three predictive-factor defaults each swapped (1.0 to 2.0, 1.0 to 2.0, 0.0 to 1.0) and each of the three assignments deleted, six mutants: "the current action's predictive factors: absent from the solve's insight they read 1.0, 1.0 and 0.0" red on each; all six survived tests/golden.py (`NO STALE FIXTURE: 56 committed fixture(s)` on each, control the same), which is why the value check is added
- the `except` path's reset deleted: "combi recount: a co-optimization pass that raises after a build publishes no fraction" red, `fraction=0.13015381942507642`

- `combi_dhw_fraction` None guard to `if False:` -- TypeError in "combi recount: the fraction is the tap's kWh ..."
- denominator without the tap (`0.0 + sum(`) -- "combi recount: the fraction is the tap's kWh over the tap's plus the space heat drawn from the store"
- draw sign (`max(float(kw), 0.0)`) -- the same check and "and no series, or no outflow at all, is no fraction"
- zero outflow to `0.0` -- "and no series, or no outflow at all, is no fraction (never 0 or 1)"
- `recount_dhw` to identity -- "combi recount (forecast)", "combi recount (forecast, solve)", "combi recount (settled)"
- `recount_dhw`'s None branch to `dhw * 0.5` -- "combi recount null control (settled)"
- the forecast's None branch always recounting -- "combi recount null control (forecast)"
- settlement booking `dhw_share` unrecounted -- "combi recount (settled)"
- reason partition reading the recounted share -- "and the totals and the spot line do not move, and the reason lines keep the duty share"
- `build` not recording the fraction -- "combi recount (forecast, solve)", "combi recount: the current action carries the solve's fraction"
- result built with `combi_dhw_fraction=None` -- the same two
- economics handed `None` -- "combi recount (forecast, solve)"
- per-solve reset deleted -- "combi recount: an optimizer's next solve with no exchange round carries no fraction from its last one"
- pending key dropped -- "combi recount: the pending snapshot carries the action's fraction"
- action key not set / guard `if True:` -- "combi recount: the current action carries the solve's fraction ..."

Two survived the first pass and were pinned before this head: the forecast's None branch (the `(space + dhw) - dhw` residue was absorbed by a sum priced at 3.0; now priced so it survives) and the per-solve reset (no pin; now a reused optimizer's zero-round solve).

## Null control

At 6aee1e5b92 tests/features_inputs.py stops at its first check (`AttributeError: module 'heatpump_optimizer.heat_energy' has no attribute 'combi_dhw_fraction'`); the same checks, run one by one at 6aee1e5b92 while they still sat in tests/features.py, each fail: the fraction, the forecast's `combi_fraction` and the result field do not exist and the settlement books the duty share ("combi recount (settled)" red with `{'planned': (0.5, 0.25), 'dwell': (1.0, 0.5), 'unplanned': (2.0, 1.0)}`); the settled null control passes at both ends, as a null must. Bitwise across trees (`repr` from the head's harness run on both trees): `predicted_savings` and `predicted_cost` identical on all four rows; `dhw_heating_cost` identical on the combi zero-round row and both separate-tank rows; only the combi exchange row moves. `tests/env_drift.py --all 6aee1e5b9277ca4291223fa50a1e3fd9221d8072`: every fixture byte-identical except the five `coord_*`, which move in their `split_method` leaves alone (claimed; no golden holds a combi store).

## Figures

- exchange row `published_dhw_heating_cost` 66.175 at 6aee1e5b92 -> 8.208 at the head; `dhw_kwh_recounted` 23.492 -> 2.914; `fraction` 0.1240362561992311; `space_drawn_kwh_th` 55.297; `tap_draw_kwh_th` 7.830: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange` (head's harness, run at the head and in a 6aee1e5b92 checkout)
- section 0 re-measured at 6aee1e5b92 with the base harness: rounds 3, worst shortfall -1.030, dhw 23.492 kWh_e, cost 66.175, tap 7.830; null rounds 0, 29.401, 5.327, 7.304, 7.830 -- identical to the design's: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange split_attrs`
- `predicted_savings` -22.6584539668547 (exchange), 28.481298803128247 (null), 25.887829501774718 (separate, both rows), identical at both trees: the same command
- `split_attrs`: 1 on the four combi hot-water readers, 0 on the space reader and every separate-tank reader, at both trees: the same command with `split_attrs`
- golden drift: 5 fixtures moved, 6 `split_method` leaves each, every other fixture byte-identical: `PYTHONPATH=tests/hastub python3 tests/env_drift.py 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 --all`
- structure: class_excess_loc 17074 -> 17070 -> 17047 and module_excess_loc 21809 -> 21808 -> 21800 against origin/main's 17049 and 21802 (the last step folds `get_current_action`'s three wrapped predictive-factor assignments into one line each over one local, paying the `except` path's three-line reset; 471b963164 and aa73002c1d recorded 17046/21799 for a loop and then a walrus form, the first red on tests/typing_ruler.py's `literal-required`, the second rewriting the text of the guard the ledger pins as get_current_action GUARD_OFF 6a806a7b, so e580f8e663 keeps that guard's text and re-records +1 each with the reason in its commit), max_class_loc 7637 flat: `python3 tests/structure.py`
- the delta's scope, `python3 tests/closure.py select --diff df3794d76d14ac077c919dcd0bea96efa5834307`: `MODE: SCOPED -- 33 script(s) run, 6 scoped out`; all 33 exit 0 at this head with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift` (tests/typing_ruler.py red on 471b963164's loop over TypedDict keys, `literal-required` +1, and green after; typing_ruler, features_inputs, golden, guard_pins and structure re-run green at e580f8e663, whose delta touches only the predictive block's lines and the budget file; tests/features_inputs.py re-run green at e6d60c2a5b). The branch's own scope against the merge base reads `MODE: FULL` (tests/case_select.py changes the gate), left to CI
- the inputs seam's 15 checks: `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`
- both spans' home `inputs`, and the freeze holding: `python3 dev/audit/harnesses/features_freeze.py --seam tests/features_inputs.py`, `python3 dev/audit/harnesses/features_freeze.py --check`
- Architecture score: dS +0.0000: `python3 tools/audit/archscore/score.py --diff 6aee1e5b9277ca4291223fa50a1e3fd9221d8072`; this round's delta dS +0.0000 NULL: `--diff df3794d76d14ac077c919dcd0bea96efa5834307`
- sibling seams, `git grep -n "_planned_split(\|\.attribution(\|_baseline_dhw_economics(\|dhw_cost\b\|dhw_share" -- custom_components/`: recounted here -- `_accumulate_energy`'s hot-water energy, cost and ledger `dhw`/`space` lines, `_baseline_dhw_economics`; duty share kept by design -- the T6 reason partition, `_settle_interval_diag`, `_interval_space_power` and every learner reader of `attribution` (design section 3); both docstrings that said the settlement and the diagnosis share one split are rewritten.

The recount's payment, inside the code it touches: the current action's duplicated valve rationale, one double `predictive_info` lookup and three narration comments (optimizer.py), the economics' restated docstring and comment (dhw_planner.py), the settlement docstring's motivation sentence (coordinator.py).

## Raise justification

tests/ci_budgets.json `script_runs_per_push` 64 -> 66 and `script_runs_full_case_pr` 76 -> 78 (over origin/main 7c9ffb609d, which recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py), under the owner's scope-all mandate 6893738184 (in force until 2026-12-15T12:00Z): tests/features_inputs.py is one more script, measured once by the closures instrument and once by the coverage fast stage, and once more each on a full-case run, the +2 per seam script features_freeze.py states.

Payments tried: the checks in tests/features.py (refused by its freeze), a span in either existing seam script (refused by the home rule), and a `seam_pins` entry (a frozen-manifest raise too), each measured below.

- the recount's checks in tests/features.py's R10-COMBI-TANK-STORE block, as the design placed them: refused by the freeze, 106797 lines against the manifest's 106609 (`python3 dev/audit/harnesses/features_freeze.py --check`, entities.py's freeze check red at 2183fcafc5's successors); netting 188 lines out of features.py would delete other groups' checks;
- one span in tests/features_plan.py or features_surface.py: the home rule names `inputs` for each split that keeps a span's modules honest (the fraction and forecast span names heat_energy, optimizer, dhw_planner, thermal_model, a four-way tie the table's order gives to `inputs`; the settlement span names heat_energy and accuracy, coordinator excluded, a tie to `inputs`), and one span holding both names thermal_model and accuracy, `model`, which has no script either;
- a `seam_pins` entry keeping the spans in features_plan.py: also a raise of the frozen manifest, and it would file heat_energy's tests under a seam that does not own them.

Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff 6aee1e5b9277ca4291223fa50a1e3fd9221d8072`)

## Red checks

- `budget-raise-gate / budget-raise-gate`, and `gate`, whose only failing input it is at df3794d76d: red by construction until an approving review lands at the head, the raise in `## Raise justification` being the one this gate exists to hold. No cheaper detector exists: the red is the approval step itself, not a defect it caught.

- `tests / closures`: red at 8340cf737d (the orchestrator's delivery-row commit on this branch, job 143670337518), re-recorded by closures-autofix at 9972369fa1 and green at every commit since, df3794d76d included. The cheaper detector is prepr.sh's closures step, which this seat skips under the scoped-prepr ruling (`PREPR_SKIP_CLOSURES=1`, tvofi 2026-11-15) and whose standing cost is a closure re-derivation per run; the repair is closures-autofix's by design (`ci-autofix.md`), so none is built.

- `tests / mutation` (job 144322181839, at 36ee0cea99; job 144188252003 before it read the same): `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 5 not started for --budget-minutes`, the five NOT RUN being heat_energy.py:306 CMP_BOUND, heat_energy.py:302 GUARD_OFF, optimizer.py:6771 GUARD_OFF, optimizer.py:6776 GUARD_OFF and heat_energy.py:306 RETURN_DEL. Cause: `drive_pool` (tests/mutation_table.py) charges each site its whole serial sweep plus the EXCLUSIVE tail at admission (5804 s shared plus 5283 s reserved for tests/stress.py and tests/harness_headers.py, 11087 s per site against 7200 s), so the five sites cannot start within `--budget-minutes 120` at any head; instrument owner R11-INSTR-mutation-proof (#4034, which added the budget). Measured by a manual lane run, no tracked tooling changed: in a clean detached worktree at 36ee0cea991a23477d29149002a3c5c3b83b78c6, the lane's own command with only the budget raised, `python3 tests/mutation_table.py --scope changed --base 2bccf085c19e7ea56403f848fe6a77a41edd8a39 --max 10 --jobs 3 --budget-minutes 900` (base = the CI merge's origin/main; no PYTHONPATH, as the lane step sets none), 2026-12-03T20:01:29Z to 20:29:37Z, exit 0: `MUTATION TABLE PASSED`, `0 survivor(s) of 5 evaluated = 0.0%, cap 20.0%`, no site NOT RUN. Null control `heat_energy.py:48 NULL_COMMENT` survived every driver (baseline tests/env_drift.py rc=0, tests/features_inputs.py rc=0, tests/guard_pins.py rc=0, each null surviving), so a kill is not the driver's own red. Per site, `PIN RE-VERIFICATION: 5 reproduced, 0 not reproduced, 0 not re-verified`: heat_energy.py:302 GUARD_OFF, heat_energy.py:306 CMP_BOUND and heat_energy.py:306 RETURN_DEL killed by tests/features_inputs.py; optimizer.py:6771 GUARD_OFF killed by tests/features_inputs.py; optimizer.py:6776 GUARD_OFF killed by tests/guard_pins.py. These agree with the reviewer's hand kills and with each site's `killed_by` row written by mutation-autofix on this branch, so no ledger change rides this handoff. Cheaper detector: the admission arithmetic, under a second (`evidence/admit_sim.py` on handoff-wip at fa561a4a41), belongs in the instrument's own admission self-test, not this group. Carry: dismissed: instrument admission limit, proposal P-R11-DRIVEPOOL-ADMISSION at round-end triage

## Unpinned sites

Each site the diff adds that the ledger's operators reach, with the run that kills it at this head (hand-applied to a `git archive` copy, or a scratch git worktree for a script that needs git); each now pinned under `killed_by` by mutation-autofix on this branch (`--pin-killed` at 36ee0cea99: nothing to pin):

- custom_components/heatpump_optimizer/heat_energy.py:302 GUARD_OFF (the None guard): TypeError in tests/features_inputs.py
- custom_components/heatpump_optimizer/heat_energy.py:305 CLAMP_DROP (`max(-kw, 0.0)` to `-kw`): "combi recount: the fraction is the tap's kWh ..." red in tests/features_inputs.py
- custom_components/heatpump_optimizer/heat_energy.py:306 CMP_BOUND (`> 0.0` to `>= 0.0`): ZeroDivisionError in tests/features_inputs.py
- custom_components/heatpump_optimizer/heat_energy.py:306 RETURN_DEL: "combi recount: the fraction ..." and "combi recount (forecast, solve)" red in tests/features_inputs.py
- custom_components/heatpump_optimizer/heat_energy.py:316 RETURN_DEL (`recount_dhw`): "combi recount (forecast)", "(forecast, solve)", "(settled)" red in tests/features_inputs.py
- custom_components/heatpump_optimizer/optimizer.py:6771 GUARD_OFF (`if result.combi_dhw_fraction is not None:`): "combi recount: the current action carries the solve's fraction" red in tests/features_inputs.py
- custom_components/heatpump_optimizer/optimizer.py:6776 GUARD_OFF (the `dhw_target_temperature` walrus guard): tests/guard_pins.py red (R11-D3-PINS-solver 119b25af, "1 of 379 GUARD PIN CHECKS FAILED"); it replaces the killed_by row 119f45d8, which pinned the guard's base text and is deleted here as stale

The diff's statement deletions, an operator the ledger does not carry, each with its disposition:

- custom_components/heatpump_optimizer/heat_energy.py:306 CONST_SWAP (`> 0.0` to `> 1.0`): killed by the tap-only case (a half kWh tap alone gives 1.0) in tests/features_inputs.py
- custom_components/heatpump_optimizer/entity.py:394 STMT_DEL (`COMBI_DHW_SPLIT`): AttributeError in tests/doc_claims.py (control green in the same worktree)
- custom_components/heatpump_optimizer/sensor.py:1896 STMT_DEL (the accumulators' `attrs = {...}`): NameError on the accumulator's attributes in `tests/golden.py --only coord_minimal` (that script's control there is this box's float-leaf DIFF, not an error)
- custom_components/heatpump_optimizer/optimizer.py:6777 STMT_DEL (the `dhw_target_temperature` assignment): tests/guard_pins.py red (R11-D3-PINS-solver 119b25af)
- custom_components/heatpump_optimizer/optimizer.py:3535 STMT_DEL (`self._combi_dhw_fraction: float | None = None` in `__init__`): equivalent; every read (`_build_result`'s argument in the solve) follows the solve's own reset at its first hot-water build, so the declaration only names the attribute where its siblings are named
- custom_components/heatpump_optimizer/payload.py:193 STMT_DEL (`CurrentAction.combi_dhw_fraction`): equivalent at run time; a `TypedDict` field is an annotation (`total=False`), which only the type checker reads

## Forward-carry

none

## Friction

none
