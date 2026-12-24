Part 2 of `R12-SEAM-plant-shape-F`: the plant model takes its limits from the configured plant (`ADR-R12-004`, in `ADRS.md` on `plan/r12`). It builds four of the group's six findings. D2-s1-04 and D2-s2-03 are closed by a reading. Part 1 (#4905) is on main.

- **D2-s1-02.** A hot-water charge into a combi store now keeps both limits of the plain tank step, the pump's maximum outlet and the store's rating, through the same two functions (`outlet_bounded_kw`, `store_step`).
- **D2-s1-03.** One coupling step between joined tanks moves at most what evens out the two tanks. The outlet's lead over the wood tank still drives the flux.
- **D2-s1-04: cured on main, closed by the reading.** 2.28 kWh at #4905's head, 0.0 at main `b669484abf`: #4859 bounds the coil by what the wood tank holds (`dhw_coil_debit`, #4648). This branch had built the same bound and drops its copy; its balance checks stay, and pass on main's function.
- **D2-s2-04.** The pump charges a buffer behind a mixing valve no hotter than its maximum outlet, one zone or two, and the refused heat is booked. Heat that is not the pump's, a wood fire or a combi store's hot-water side, is not limited by it. The plan's charge ceiling, its ceiling repair, the thermostat's hold and the published store read the same figure (`buffer_charge_max_c`). With joined tanks the limit applies to what is left of the pump's heat after the crossing: the review of `f75908e1` found the clamp subtracting the crossing twice, fixed in both twins, with its own table.
- **D17-s1-03.** All eight values of the two-zone page turn Automatic on. The parent had already added the two floor heat losses; the floor-area share and the solar orientation were left.
- **D2-s2-03: not reproduced, closed by the reading.** The one-zone flow curve already reads the house's own coefficient: 0 % at this base, 36.5 % at `1e15e4d4bf~1`, the commit before the parent's fix (#4431). No code here.

## Release notes

An install with the two-zone model on Automatic that has saved only a floor-area share or a solar orientation becomes two-zone at this update; Off keeps one zone.

- Joined tanks: with the wood tank as warm as the buffer or warmer, the model now moves no heat into it, where the outlet's lead alone used to. This is the bound the finding names. The share learner (`coupling_sample`) is unchanged and still samples such intervals. The estimator's fixture stood in that state (buffer 45, wood 60) and now has the buffer at 62.
- An install that enters no maximum outlet keeps its walk bit for bit, except where D2-s1-02's rating or D2-s1-03 binds.

Alternatives not taken: a third and fourth copy of the outlet clamp in the scalar and batch two-zone steps (the three copies of the tank clamp are one function instead, `tank_charge_rate`); lowering `buffer_max_temp` to the outlet, which would also stop a wood fire.

The text findings the brief lists: no sentence known to be theirs is changed. This diff rewrites the sentences it makes untrue: two passages of `docs/how-it-works.md` (joined tanks, the charging outlet), one added there for the coil, and one row of `docs/configuration.md`. Their findings stay with their text groups. Lead 8 (the layout editor) was built in #4905.

## Head

`a5b7c9e95d154b81d72f2c481df33857fb08c926` is `4e69b11a` with #4909's fix `ab8f1d38` merged in by the repository's merge drivers, with no hand resolution.

`4e69b11a31fa53b38b23aba883c777dff9e29ace` is `1a9285d3` with regret-installs' `c93e0369` merged in by the repository's merge drivers (plain text conflicted in `tests/structure_budgets.json` alone). It is for the case that #4909 lands first.

`1a9285d3d9af805f185e58afab0afbb2e6dfa2af` lands after #4845: it contains #4845's head `0437a8e4`.

`a12036a4965d6cb2f15d2b089ba67ef10de42259` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4908.md`. The authored code head is `5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40`.

`5e3a5bae689ad27bceee58bdbe9b7e06e2d393a2` merges origin/main `0ad00ad3c4` into the authored code head `5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40`: the change `f75908e1`, stacked on #4905's head `afc15947a3`; a merge of `origin/main` `b669484abf32c74ee2fb01b441fda0407ac87a36`; and the review's fix. The merge was a real conflict: #4859 changed the same functions. Its owners are kept and this change sits on them.

Hunks of `thermal_model.py` where the merge had to choose:

1. The `valve_store` import list: the union of both sides.
2. `combi_dhw_net_kw`: main's signature (`dt_hours`, `level_kw` by keyword), delivered-heat law and cold-water floor; this change's outlet and rating limits run before that floor.
3. `combi_dhw_net_series`, signature and call: main's.
4. The batch's valve conductances: main's `ua_valve`; the two-zone pair through `two_zone_uas`, the same floats.
5. The batch's call of `single_valve_rates`: main's `exo_sub`, plus `pump_kw=pump_heat_i`. The two-zone clamp beside it reads the same `pump_heat_i`.
6. `simulate_trajectory_with_dhw`'s call of `combi_dhw_net_kw`: main's.
7. `apply_dhw_coil`, docstring and debit: main's `dhw_coil_debit`; this branch's `held_kw` and `coil_held_kw` are gone.

In `dhw_planner.py` and `optimizer.py` every conflicting hunk is main's.

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/valve_store.py:109 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

Each fix broken by hand at this head, the added sections of `tests/features_model.py` and `tests/features_plan.py`:

- D2-s1-02, the charge unbounded: 3 red. With only the rating dropped: 2 red.
- D2-s1-03, the bound back on the outlet's lead: 2 red.
- D2-s2-04, the outlet cap off: 5 red, among them the solved plan. With only the crossing left in the clamp's pump heat: 1 red, the joined-tanks table.
- D17-s1-03, the two keys removed: 1 red.

Mutants the diff draws (`python3 tools/audit/seat/mutant_run.py --diff`, max 120, run before the merge and the survivors re-driven after checks were added): every survivor has a killing check except two equivalents. One is triaged in the ledger (`outlet_bounded_kw`, CMP_BOUND). The other lowers the 1e-6 h step floor in `tank_charge_rate` to 1e-7 h, which no caller's step reaches.

The ledger marks of lines this diff removes are deleted. `_tank_bounded_draw` is public now that the batch step calls it, so its four marks move with the name.

## Unpinned sites

- `custom_components/heatpump_optimizer/thermal_model.py:660 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:660 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2235 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2244 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 CLAMP_DROP*3`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:3695 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:191 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:192 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:193 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:195 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:355 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:410 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:423 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:444 CLAMP_DROP*2`: pinned by mutation-autofix

## Null control

D12 matrix, 24 steps of 0.25 h at 4 kW electrical, 0 degC, starts at 40, 54 and 56 degC. "Past" is the highest tank temperature over 55 degC with a 55 degC outlet entered, from any start at or below it:

| store | one zone | two zones | none entered against 200 degC entered |
|---|---|---|---|
| 100 L tank | 0 | 0 | bit-identical |
| 35 L tank, sub-stepped | 0 | 0 | bit-identical |
| combi store | 0 | 0 | bit-identical |
| wood tank as its own store | not a one-zone plant | 0 | bit-identical |
| slab fed direct | not a one-zone plant | 0 | bit-identical |

- With none entered every row passes 56 degC. The batch twin equals the scalar walk bit for bit in all 72 walks.
- Joined tanks, 45 starts (buffer 55 to 69 degC, wood 20 to 54 degC, 3 to 12 kW): in the 15 where less crosses than the pump makes, the pump never leaves the buffer colder than with it off, and never hotter than it started. Before the review's fix 12 of the 15 were colder. In all 45 the pump's heat is in the two tanks or refused to 1e-9 kWh, and the batch twin is bit-identical.
- With a 25 kW fire the shared tank still passes 55 degC with the pump off and on.
- D2-s1-03: a small flow keeps the outlet-driven flux.
- `GOLDEN_MODE=drift` against `origin/main` (`tests/env_drift.py --all`): exit 0, no fixture claimed.

## Figures

The finders' harnesses are not on origin, only their claim, metric and perturbation (`design-input/r12-finding-texts` `f6b271e88e`; the six sections are unchanged from `50a5698172`). These are my own measurements of those metrics, from a scratch probe on the production functions:

| finding | finder's reading | #4905's head | main `b669484abf` | head |
|---|---|---|---|---|
| D2-s1-02, K past the outlet (no offset) | 15.0 | 15.0 | 15.0 | 0 (peak 0.09 K under) |
| D2-s1-03, K of overshoot | 5.0 | 5.0 | 5.0 | 0.0 |
| D2-s1-04, kWh | 2.28 | 2.28 | 0.0 | 0.0 |
| D2-s2-03, relative COP error | 23.6947 % | 0 % | 0 % | 0 % |
| D2-s2-04, K risen from 56 degC | 0.9884 | 30.6 (35 L tank) | 30.6 | 0 (falls 0.14) |
| D17-s1-03, fields of 8 | 4 | 2 | 2 | 0 |

My D2-s2-03 and D2-s2-04 set-ups are not the finder's (its volume and climates are not in the text), so those two compare in sign, not in size.

- New checks: 19 in `tests/features_model.py` and 5 in `tests/features_plan.py`, none in `tests/features.py`, reading their plants from six added `tests/plant_cells.py` cells. Before they were split by seam, the section run against #4905's head: 6 of its first 7 checks red, then it stops on the planner's added argument.
- The coil balance is driven over 120 inputs (5 wood temperatures from below the inlet to 90 degC, 4 draws, 3 tank temperatures, 2 steps); the coupling over 36 (4 offsets, 3 capacity pairs, 3 temperature pairs).
- Seams that charge a store from the pump: `simulate_dhw_step` (already bounded), `combi_dhw_net_kw` (closed here), `single_valve_rates`, the two-zone step and its batch twin (closed here, one function). The unvalved buffer is a pass-through and is not charged.
- `python3 tests/structure.py`: passed. `class_excess_loc` 16227 to 16215 and `module_excess_loc` 21371 to 21358 against main, re-recorded downwards; nothing raised.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`
- `tests/closures.json`: the recordings of `tests/features_model.py` and `tests/features_plan.py`, by `tests/derive_closures.sh --single` on Linux, because both now read `tests/plant_cells.py`.
- `python3 tests/closure.py select`: MODE: SCOPED, 39 scripts.
- Runs at this head, each exit 0 so far: `tests/features_model.py`, `tests/guard_pins.py`. At the merge commit `35745f0f97`: `tests/env_drift.py --all` against `origin/main` (drift mode). The other scripts the scope names are still running at this head; this line is replaced when they finish.

## Red checks

- `arch-score / arch-score` at `1a9285d3`: red because the body had no line for `coord_footprint`; answered under `## Architecture score`, no code change. Cheaper detector: `tools/audit/archscore/gate.py` with the body, run before the push, a few minutes a head.
- `tests / mutation` at `1a9285d3`: added mutation sites unpinned, 559 against 539; `mutation-autofix` pins the killed ones, survivors go to the coordinator. Cheaper detector: `prepr.sh` step 6d, which names unpinned sites before the push.

- `tests / replay` at `a12036a4` (job 159264189784): 1 of 232 checks failed, `install-away.json: cycle_cost`, `loop_cpu_ratio` 0.2724 over its budget 0.2503. Read as runner noise. The ratio divides the loop's CPU time by a ruler timed on the same runner: here the loop took 22.6 ms and the ruler 82.9 ms, against 24.9 ms and 134.2 ms at `3333c944` (#4855's head), so the loop was not slower, the ruler was faster. Counted instead of timed, one install-away replay makes 2 077 225 Python calls on the loop thread at `3333c944` and 2 081 934 at `1a9285d3`, 0.23 % more (solver cut to one iteration at both; time inside numpy is not counted). No code change. Cheaper detector: that call count, `dev/audit/harnesses/r11_replay_loop_span.py`, which does not depend on the runner's speed.

- `tests / nightly-status` at `0437a8e4` (#4845's head, job 159275779820): it reports a failed nightly lane of main, not these changes, and is not a required check.

Carried in from #4845's commits, which this head contains; the answers are #4845's own:

- `tests / nightly-status` at `0437a8e4`: main's scheduled nightly run 51476353030 failed; it is not a required check and this change did not cause it.

Carried in from #4855's commits, which this head contains; the answers are #4855's own:

Carried in from #4907's commits, which this head contains; the answers are #4907's own:

Carried in from #4843's commits, which this head contains; the answers are #4843's own:

- `governance / wave-script` at `c0d43e053a` (job 159140921162): `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904
  repaired it. This head holds #4904, and the same check is green on main `7e94959a` (job 159154055304). The cheaper detector is the script itself, run locally.
- `gate` at `c0d43e053a` (job 159146400444): it aggregates that red and runs that were cancelled before a verdict, `governance / env-matrix` among them.
- `check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): refused this diff merged with main `7e94959a`; repaired as described under `## Head`. That command is
  the cheaper detector; it exists.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
Repair round 1: `tests/entities.py` caught `archscore.shared_inplace_writes` above its `ci_budgets.json` row on a draft of this repair, before any push. The seeding became a method of the class that owns the fields. No CI run exists at the new head.

- `tests / typing`: red on a commit of the batch below this head, not on this group's. Of the 11 commits in `origin/main..3a00e18d32`, the check ran on three and none failed: `3a00e18d32` and `8f4b36f271` success, `74a9878f59` cancelled. `tests/typing_ruler.py` exits 0 at `6acc8043fc`. The cheaper detector is that script, 23 s here, already in the scoped gate.

- `governance / policy-docs` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / closures` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: `tests/class_ratchet.py` read N-stale-step-actuation 31 above its record of 30 before this merge. The cause was the enumerator, fixed by #4873, which this head now holds: the script exits 0 here with every count at its record.
- Repaired here, both red at `8f4b36f271` (run 51210915602) and green at main `c2f41ca8ac`:
  - `tests / fast (3.14, 2/4)`: `tests/entities.py` had 3 failures because `ComfortLearner.observe_quiet_period` was not in the N-confounded-learner census. It is registered as guarded.
  - `tests / fast (3.14, 3/4)`: N-silent-zero read 53 above 52. A setpoint override refused by a freeze now logs the reason instead of returning silently.
  - `tests / mutation`: 26 unpinned sites. All 26 are pinned here by `tests/mutation_table.py --pin-killed`, 0 left.
- Cheaper detector: `tests/class_ratchet.py` takes under a minute, and the fixer's scoped gate already names it. The first handoff did not list it.

- `pr-contract / pr-contract`: red at `1959104b71` (job 159182258617, a commit of #4859 that this head holds) because the body then did not name `governance / wave-script`; no code check. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body` with the red list, which answers in seconds.


`tests / class_ratchet`: red at `a1f7a189d9` on `P11` and `N-swallowed-failure`, repaired here. Main holds #4874's enumerator, and against it this head reads `P11` 19 against 19 and `N-swallowed-failure` 54 against 54. `python3 tools/audit/classes/ratchet.py --class <id>` is the cheaper detector, it exists, and it answers in under a minute.

`tests / product_reads`: `--self-test` red at `a1f7a189d9` for the two modules missing from `HOLD_MODULES`, repaired here; that self-test is the cheaper detector, it exists, and it answers in seconds.

`tests / briefs`: `policy_lint.mjs --pr-body` finds it red on an earlier commit of the pull request's history, from the batch once merged into it. At this head `node tools/policy/brief_lint.mjs` reads 0 errors across 46 files; that linter is the cheaper detector, it exists, and it answers in minutes.

`tests / typing`: read red the same way, on an earlier commit of that history. At this head `python3 tests/typing_ruler.py` passes; it is the cheaper detector, it exists, and it answers in minutes.

The earlier rounds' reds, each at the head it names; the `tests / mutation` entry's sites are now pinned:

`gate`: red at `28028f372e` because the runs beside it were still being judged, which is all its log names; `tests / mutation` and `tests / closures` below are the reds it waits on. The stand-in run of the scoped suite at that commit was red on `tests/stress.py` and `tests/harness_headers.py`, both CPU-cost bounds; the second passed alone. No cheaper detector exists for a cost bound than the run that measures it.

`tests / closures`: `UNDER-SCOPED` at `28028f372e` for `tests/features_actuation.py` (4 files), `tests/features_cycle.py` (1) and `tests/features_model.py` (1). `closures-autofix` repaired it there; the rebuild records the same entries again with the tool, and `python3 tools/pr/ci_predict.py --base origin/main` predicts no red. The cheaper detector exists: `./tests/derive_closures.sh --single <script>` on each touched script.

The stress sweep (`tests/stress.py`): 68.90x in the gate and 76.60x alone against the 68.54x budget at `28028f372e`, on a shared cloud box (the stand-in run's record, on ref `probe/rev-4854-10589410`). Its recorded closure in `tests/closures.json` holds one file of this diff, `pump_mode.py`, whose change replaces a failed write's log call with `log_held`; no solver file is touched. The control, on ref `probe/r12-stress-main` (`fcfc63be6d`), one pass per tree on one four-core cloud box: main at this branch's merge base `c2f41ca8ac` reads 70.00x, main at `a1e6856484` 72.11x, `28028f372e` 70.97x, each over the budget. The head reads inside main's own range, so the red is the box's; the record itself says one pass is not a stable verdict. At this head, one pass on a four-core cloud box against main `d46b45d398`, is green: 136 of 136 checks, the whole-solve CPU median 1.109x of the baseline beside it.

`tests / mutation`: red before the review repair on sites with no ledger row; each now has one, and none is unpinned at this head. `python3 tools/pr/ci_predict.py --base origin/main --only mutation` is the cheaper detector, it exists, and it answers in about a minute; it found the 15 pins this diff made stale, which are deleted here.

`tests / class_ratchet`: red on this branch's own run before the handoff (`P11` and `N-silent-zero` above their counts), repaired in `f31ab27868`; `python3 tools/audit/classes/ratchet.py` is the cheaper detector, it exists, and it runs in minutes.

`tests / features`: three checks red on this branch's own runs before the handoff, the three named under `### What changes`. `tools/audit/seat/features_block.py` on that block is the cheaper detector, it exists, and it answers in seconds.

`tests / entities`, the `tests/features.py` freeze check: red on this branch's own run before the handoff, a section placed in a seam script that is not its home. Repaired by moving it to `tests/features_actuation.py`, `_rb_coord` shared from `tests/plants.py`. `python3 dev/audit/harnesses/features_freeze.py --check` is the cheaper detector, it exists, and it answers in seconds.

`check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): red on the earlier rebuild once merged with main, D5 seat `s2` over 4500 units; repaired by the seat move under `### What changes`. That command is the cheaper detector, it exists, and it answers in seconds.


- `arch-score / arch-score`: red at `b1ba6677b1` (job 159226021949) because the body had no line for `coord_footprint`; answered under `## Architecture score`, no code change. The cheaper detector exists: `python3 tools/audit/archscore/score.py --diff <merge base>` before the push names the metric, and it answers in minutes.

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- `tests/class_ratchet.py`: was red at `885689e75a`, `N-stale-step-actuation` 27 above its recorded 26. Main reads 25 and #4855 alone 26; the two seams the merge of #4855 with #4872 added were `_grid_view` and `_freq_view`. Neither writes to a device: the enumerator joins an undecided call by its bare name, and its path from `InputReader.read` ran through `whatif.steady_pair`'s callback parameter `build` to the optimizer's `build`. `b4f2483208` renames that parameter `make_job`; the class reads 26, both views reach no write, and every caller passes it by position. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/n_stale_step_actuation.py` on the merge of the two.
- `tests / closures` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: red on the class ratchet, `N-stale-step-actuation` seams=31 above 30 (#3764); the row `tests/class_ratchet.py` below answers it.
- `gate`: the aggregate. Job 158275950279 at `81019ef910` failed because run(s) 51231848083 and 51239601440 at that head were still being judged and their gate decides; its log names no failed lane. It has no cause of its own and no cheaper detector.
- `tests/class_ratchet.py`: was red at `2479d9c289`, `N-stale-step-actuation` 31 against its recorded 30 (#3764). The added row was `_freq_view`, which publishes a dict and writes to no device; the old enumerator joined calls by bare name. #4873 is now on main and resolves the receiver: at `638142e321df70fcb00cc6abe9baf4b22d3987e2` the class reads 26 at its recorded 26, and `python3 tests/class_ratchet.py` ends `failed=0`. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/ratchet.py --class N-stale-step-actuation` before the handoff.
- `tests / typing` (job `158180632437`, at `d78ba59519`): red on a commit of #4842 that the batch tree carries, one mypy error above the recorded 0. It is not this group's: the lane's pinned mypy passes on the base and on this head (`python tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED` at both). No cheaper detector is owed here.
- `tests / mutation`: was red on the 21 unpinned sites, which are now pinned in this diff. Cheaper detector: `tools/pr/ci_predict.py --only mutation`.
- `tests/stress.py`, `tests/harness_headers.py`: not run locally; both need the machine to themselves and are left to CI.


- `governance / wave-script` at `81a35b0c` and, below #4843, `1959104b` and `c0d43e05`: `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904 repaired it there; this head holds #4904. The cheaper detector is the script itself, run locally.
- `gate` at `81a35b0c`: it aggregates that red and runs that were cancelled before a verdict. It has no cause of its own.
- Reds at commits of the pull requests below this one (#4843, #4859, #4907, #4855): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `tests / mutation` and `tests / mutation-autofix` at `ad1ea5dc9a`: the unpinned sites of finding 1, repaired here. The cheaper detector exists: `tools/pr/ci_predict.py` lists added unpinned sites before a handoff, and it lists none now.
- `tests / fast (3.14, 4/4)` at `ad1ea5dc9a`: `tests/class_ratchet.py`, N-swallowed-failure 56 over 54, inherited from main. Main repaired it in `0c3dbf01`, which this head contains; the script passes here. The same script runs locally before a handoff.
- `tests / closures` at `ad1ea5dc9a`: cancelled, no failing script named. No cheaper detector: the limit is the runner's.
- `gate` at `ad1ea5dc9a`: the aggregate of the above. It has no cause of its own.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: on `main` in `tests/entities.py`, on a line this pull request does not change. The template is rendered in a test and compared as text. No cheaper detector: the alert is CodeQL's own.


- `mutation`: the unpinned sites above, each killed by a check of this diff and pinned by `mutation-autofix`. No cheaper detector: `prepr.sh` step 6d already names them before the push.
- `tests / mutation` at 5d8cfe4d2524: red by construction on the 17 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`




