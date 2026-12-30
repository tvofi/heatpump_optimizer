Fix review: changes needed 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d

Part HOUSES, difference review of e6494df9f1ae41f006d10eac922fbf4f9bd0d47b..3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d, first round on the joined tree. Lines are the head's. Harnesses are in `harness/`, output in `out/`.

**In short.** The production repairs the two reviews asked for are here and work (one test repair, 3b, is not whole): each reproduction that was red at its old head is green. The join lost nothing and doubled nothing. No case was found where the new commits write a higher temperature or start a pump that was held off. Five things need a change, all small: one learned or set value is lost in a house that has not changed (1), a required script stops at a tenth of its length and is red behind that (2), the fixture check is red (3), and two repairs can be removed without any script I ran turning red (4, 5).

## New findings, worst first

### 1. A buffer loss rate the owner has set is thrown away at the first start of the new version
- Where: `custom_components/heatpump_optimizer/thermal_learning.py:152`, `_buffer_load_key`, through `_anchor_moved` (382a0517a3).
- House: any whose owner has set `buffer_cooling_rate` with the service `set_thermal_parameters`, and whose learner has counted no sample since. The service itself sets the count to 0. In a house with a throttling valve the learner never samples, so there the count stays 0 for good.
- What happens: a store from the version before has no volume anchor. With 0 samples that is read as "the tank was changed", the rate goes back to the default for the tank's size, and that is saved. Nothing in the house has changed.
- See it: `harness/buffer_rate.py save` on the base, `load` on both. A 500 L tank set to 0.42 °C/h: 0.42 after a restart on the base, 0.163 here, in the plan too. With 12 samples: 0.42 on both. A store written by the head itself is kept, and a real change of volume resets it, as meant.
- Smallest repair: treat a store without an anchor as unchanged: pass `None` instead of the sample count in `_buffer_load_key`. Tried on a copy: 0.42 is kept, and the reset on a changed volume still works. Add the check (an old store, 0 samples, a set rate).
- Carry: #4997

### 2. `tests/features.py` stops at a tenth of its length, and behind the stop it is red
- First stop: line 9239 of 105279. `thermal_learning.py:802` (3321d46ddb) reads `config().heat_pump_power_entity`; the stand-in `_LearnPersist` hands out a plain dict. In the product `config()` is always an `EntryConfig`, so no house is touched.
- Second stop, met once the first is repaired and also at the commit before (b6c476d2ee): line 77499, `_flow_target` with a stand-in that has no `params`. **This is finding 3b of the safety review, not repaired**: a0ecb90f99 gave `params` to the stand-in at line 77479 only; the next one has none.
- Between the two stops three checks fail that the base passes:
  - "a learners reset drops every learned key ...": the new key `buffer_tank_volume_anchor` stays after a reset, as the other anchors do. The test's list of kept facts lacks it.
  - "without the probe the entry is invalid and the requirement says why": the old wording; f00b78feaf changed it.
  - "registry (d): ... one that restores saves it once": two entities now give two saves (a0ecb90f99). That is the repair of the safety review's finding 4; the check states the old rule.
- That is all: with both stops taken out of the way on a copy, the script runs to its end and exactly these 3 of 6440 checks fail. The base passes all 6440.
- Smallest repair: the two stand-ins (`EntryConfig.from_mapping({})`; `params=None`), then those three expectations, then run the script to its end.
- Carry: R12-CLASS-CLOSE-PRODUCT

### 3. `tests/env_drift.py --all` is red: six unclaimed drifts
- Where: `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, `coord_two_zone`, four leaves each. All 24 are the two reworded setup texts of f00b78feaf in `topology.py` (`catalog[0].description`, `catalog[2].requirement`). No number moves.
- Same six against `origin/main` and against the base, so they come from this range.
- Smallest repair: claim the six in `tests/golden/claimed_drift.txt` with that reason, and update the text leaves as the fixture rules allow.
- Carry: #4965

### 4. The cap on the power-feedback loop (33) can be removed and none of three scripts turns red
- Where: `pump_arbiter.py:949`, `_feedback_bounds`; the pin is `tests/guard_pins.py:17955`.
- The product is right. The pin's loop never runs: `_feedback_on` wants the planned power under the pump's maximum, and the pin plans 5.0 kW on a pump whose maximum is 5.0.
- See it: without the cap a combi store limited to 45 °C is written 46 to 55 °C again (`repro/r33.py` of the safety review), and `guard_pins.py`, `features_actuation.py` and `features_inputs.py` all stay green. It is the only guard on the finding that review put first.
- Smallest repair: give that one case a plan of 3.5 kW. Tried (`harness/pin_repair.py`): 45.0 with the cap, 55.0 without it.
- Carry: R12-CLASS-CLOSE-PRODUCT

### 5. The exact scalar-against-batch check does not see its own repair removed
- Where: `tests/guard_pins.py`, the pin `r12-late-4967-1b`; the product line is `valve_store.py:917`, in `_step_series_lift`.
- The product is right: 0 differences in all 32 rows. But the pin compares at 4.3 kW, a value whose repeated sum happens to round to itself. With the averaging removed, up to 196 of 600 steps differ again and `guard_pins.py` stays green. `features_model.py` stays green too.
- Smallest repair: 2.8 kW instead of 4.3. Tried (`harness/parity_pin.py`): equal with the repair, unequal without it, at 100 and 300 L.
- Carry: #4967

### 6. Note: a stale room or outdoor reading in the arbiter is not pinned
- Where: `coordinator.py`, `arbiter_inputs`, `room_r.ok` and `out_r.ok`. Dropping either condition leaves `guard_pins.py`, `features_actuation.py` and `features_inputs.py` green. The tank and hot-water halves are pinned. The product is right (`repro/r39.py`).
- Smallest repair: a stale room and a stale outdoor reading in the pin that already has a stale tank.
- Carry: R12-CLASS-CLOSE-PRODUCT

### 7. Note: the docstring still promises what the plan does not do
- `emitter_learning.py:4` says "any mix of emitter kinds within a zone"; `docs/configuration.md:1456` now says rightly that such a floor stays at its nameplate.
- Carry: #5016

## Every finding of the reviews named

"Red, green" means the finder's own reproduction at the old head (or at the base for the late reviews) and at this head.

### pre-t-review-m2-safety-f7d6eeec

| finding | repaired by, where | state | evidence |
|---|---|---|---|
| 1 combi store over its limit through the feedback loop | a0ecb90f99, `pump_arbiter.py:949` | REPAIRED, not pinned (finding 4) | red 46, 48, 50, 53, 55; green 45.0 five times. Through the coordinator, supply 52: 55 to 51. Null: separate tank unchanged |
| 2 higher hot-water set-point with two probes | a0ecb90f99, `coordinator.py:3234-3236` | REPAIRED | red 30.0, green 22.0. Null: two tanks 30.0 on both. Mutants "rule gone" and "hot water first" turn the c39 pin red |
| 2, second half: buffer probe only, store falls | same | REPAIRED | red 41, green 25 |
| 3a `features_inputs.py` red | a0ecb90f99, same lines | REPAIRED | rc 0, 400 checks |
| 3b `features.py` stops in `_flow_target` | a0ecb90f99, `tests/features.py` | NOT REPAIRED | the stand-in at line 77479 has `params` now, the next one at 77499 has not: the same traceback there, and an earlier one besides (finding 2) |
| 3c `entities.py`, three checks | 272e3db69a, a0ecb90f99, `wood_fuel.py:404` | REPAIRED | rc 0, 3501 checks |
| 4 a cut-off restore writes the first original twice | a0ecb90f99, `off_restore.py:604` | REPAIRED | red: A back to 35; green: the person's 50 stands. Without the save per key the c51 pin is red. A disk that refuses the save still hands back both entities (`harness/save_fails.py`) |
| 5 price bound drops small currencies | a0ecb90f99, `scenario_offer.py:514` | REPAIRED | HUF 1600, IDR 1445, VND 2500 lost, now kept. 1000 again turns the c60 pin red |
| 6 three surviving mutants | a0ecb90f99, `tests/guard_pins.py` | REPAIRED for the three named | return offset, outdoor, stale tank each turn a pin red; see finding 6 |
| 7 note, bounds on very large plants | none | DISMISSED WITH REASON | the review's own dismissal |
| 8 note, space set-point in a disinfection step | none | DISMISSED WITH REASON | the review's own dismissal |
| 54 item 12, "not reproducible" is the wrong reason | none found in the range | NOT REPAIRED | a record, no code. Carry: R12-SIMPLIFY-P12 |
| combined tree: the stop may switch itself off | not reached: `combi_store_limited` and `pump_heat_stop_c` still exist here (`thermal_model.py:722`, `730`) | DISMISSED WITH REASON | the stop is in force here. The warning still holds for the big batch. Carry: R12-CLASS-CLOSE-PRODUCT |

### pre-t-review-m2-heat-fe8fa4f6

| finding | repaired by, where | state | evidence |
|---|---|---|---|
| 1 scalar and batch differ in the hybrid step | 895c12a9a2, `valve_store.py:917` | REPAIRED, pin does not see it (finding 5) | steps: red in 6 of 16 rows, up to 196 of 600; green 0. Trajectories: red 13, 5, 10, 7 of 24; green 0 in 16 rows |
| 2 four parts removable unseen | 895c12a9a2, `tests/guard_pins.py:17799`, `17826` | REPAIRED | all four turn a pin red now, and so does factor 4 to 2.5 |
| 3 note: false shift without pump entity or flow meter | none | NOT REPAIRED | still -6.7 K, as on the base. Carry: #5016 |
| 4 note: a hybrid solve costs about twice the old | none | NOT REPAIRED | 14.6, 11.8, 14.1 CPU s here beside other work, against 9.6 to 12.1 in that review: no gain, no clear loss. Carry: #4967 |
| 5 note: comment in `tests/stress.py` | 895c12a9a2, `tests/stress.py:3892` | REPAIRED | read |
| 6 note: large tank with a capped source gets one substep | 895c12a9a2, `valve_store.py:885` | REPAIRED | worst store error at 1000 L, 15 min: 1.05 to 0.15 kW, at three times the emitters 3.39 to 0.42. "One substep" turns a pin red |
| 7 note: pump entity neither on nor off | none | DISMISSED WITH REASON | the review's own dismissal; still 0 |
| 8 note: two hybrid checks fail in `features_model.py` | in the base already | REPAIRED | rc 0, 1167 checks; the finder's copies 9 of 9 |

### pre-t-late-5016

| finding | repaired by, where | state | evidence |
|---|---|---|---|
| 1 standing loop lowers the curve | 054b8b7a3c, `valve_store.py:1640`, `emitters.py:735` | REPAIRED where a sensor shows the stop | -8 °C, one zone: shift -11.1 to 0, 13.2 to 33.6 kWh, coldest 17.01 to 19.53. Two zones: 17.79 to 19.50. 5 °C: 19.30 to 20.07. Null: running loop unchanged. The -3 K that stayed 8 h is gone. Mutants red |
| 2 floor with two kinds of emitter | 054b8b7a3c, `docs/configuration.md:1456` | NOT REPAIRED in the product; the doc line is | see finding 7. Carry: #5016 |
| 3 unseen pump teaches weak emitters | 054b8b7a3c, 895c12a9a2, `thermal_learning.py:378` | REPAIRED | red 0.100 for a true 0.30; green: nothing learned, reason `no_pump_heat`. Cost: such a house learns nothing even when nothing is hidden, as before #5016 |
| 4 diagnostics do not say why | 054b8b7a3c, `emitter_learning.py:630` | REPAIRED | four houses: `collecting`, now their own reason |
| 5 flow meter at zero does not stop the learner | 054b8b7a3c, `emitters.py:735` | REPAIRED | water moves True to False; shift -7.2 to 0; mutant red |
| 6 `states_disagree` on a right value | 054b8b7a3c, `emitter_learning.py:808` | REPAIRED | hours in the state over 80 rows: 166, 61 and 10 in three rows; now 0 in all. The learned values of the metered two-zone rows are the same at both ends |
| 7 to 9 notes | none asked of the product | DISMISSED WITH REASON | the review's own; the six red checks of note 9 are green here |

### pre-t-late-4962

| finding | repaired by, where | state | evidence |
|---|---|---|---|
| 1 standing water taken for a cooler curve | 054b8b7a3c, `coordinator.py:4407` | REPAIRED | real input cycle: -1.04 K in four steps, now 0 in all; null, pump on, -0.02 at both. Mutants of both wirings red |
| 2 header of `pump_schedule.py` | 895c12a9a2, `pump_schedule.py:14` | REPAIRED | read |
| 3 `docs/architecture.md`, fuse advisor | 054b8b7a3c, line 147 | REPAIRED | read |
| 4 harness broken for two zones | 054b8b7a3c, `r12_circulation_tank_stop.py:65` | REPAIRED | read, not run |

### pre-t-late-4967-4958

| finding | repaired by, where | state | evidence |
|---|---|---|---|
| 1 a hybrid solve costs ten times | 054b8b7a3c, `valve_store.py:885` | REPAIRED | 56 to 63 CPU s a solve in that review, 12 to 15 here. The law holds, see the heat table |
| 2 hybrid checks from before the law | in the base already | REPAIRED | `features_model.py` rc 0; "with the tank at return and net power zero" is back at line 1378. The step-averaged check was not found under its old name |
| 3 the lane runs near its time limit | none | NOT REPAIRED | `timeout-minutes: 15`, fallback still 2.0 s. Not a house matter. Carry: R12-OWNER-SETUP-TESTS |
| 4 note, text of #4967 | none | DISMISSED WITH REASON | the review's own |
| 5 note, `--allow-known-d2-red` | none | NOT REPAIRED | still there. Carry: R12-OWNER-SETUP-TESTS |

## The join

Patch against patch, every added and removed line (`harness/join.py`):

| original | here | lines | difference |
|---|---|---|---|
| fe8fa4f60f | 054b8b7a3c | 942, 936 | `tests/structure_budgets.json` only: the base already held these values |
| bbd66bd967 | 895c12a9a2 | 1308, 1308 | none |
| f7d6eeece8 | 3b83a55e44 | 498, 496 | the same file only: 14719 and 17902 became 14716 and 17901, counted on the joined tree |
| 65093fe1b9 | 272e3db69a | 110, 110 | none |
| d7fe903fc0 | a0ecb90f99 | 222, 222 | none |

- No original commit is without a counterpart. Every product line the early commits added and the head no longer has was replaced by a later commit of the range on purpose.
- No function or class is defined twice that was not so at the base, and no pin group runs twice. The `time.sleep(0)` in `dhw_charges.py` that came back in an earlier merge is gone.
- The budgets end under main's in all three metrics, and `tests/structure.py` passes.

## The later commits

- **a0ecb90f99**: 5760 combinations of duty, boost, unit, limit, weather and supply: none higher than without the stop, idle stays at its gate. The hot-water set-point is lower or equal in the combi cases. No start of a held pump was found.
- **382a0517a3**: finding 1. Otherwise an unchanged volume keeps the rate and writes nothing.
- **2e7b837081**: removes two notices. Whether a floor return seeds the slab is the same in 432 of 432 cases (`harness/judge_grid.py`).
- **6e823b02f3**: refuses more draws for the emitter learner and drops no stored value. Without it two named checks of `features_model.py` turn red.
- **651922375b**, **b6c476d2ee**: tests only. The second lowers a test value to 15 kW, under the new bound of 100 kW.
- **3321d46ddb**: the same setting under another spelling; finding 2.
- **895c12a9a2** drops, once, what the emitter learner stored in a house without a power or heat meter. That is the repair of 5016 (3), and such a value was learned on unproven pump stops.

**The same plan, bit for bit.** The curated houses through the real coordinator, two solves each: 27 of 27 houses without a hybrid source are equal in power, hot water, cost and room course. They cover one and two zones, no valve and valve, 35 to 500 L, combi, wood and wood coil. The three with a hybrid source differ, as the repair means. In `env_drift.py` against the base no plan fixture moves at all.

## Commands

`PYTHONPATH=tests/hastub`, threads pinned to 1, this head unless said.

| command | rc | last line |
|---|---|---|
| `python3 tests/features_actuation.py` | 0 | ALL 738 FEATURE CHECKS (ACTUATION SEAM) PASSED |
| `python3 tests/features_model.py` | 0 | ALL 1167 FEATURE CHECKS (MODEL SEAM) PASSED |
| `python3 tests/features_plan.py` | 0 | ALL 702 FEATURE CHECKS (PLAN SEAM) PASSED |
| `python3 tests/features_dhw.py` | 0 | ALL 253 FEATURE CHECKS (DHW SEAM) PASSED |
| `python3 tests/guard_pins.py` | 0 | ALL 1055 GUARD PIN CHECKS PASSED |
| `python3 tests/env_drift.py --all` | 1 | machine where golden.py already reports them as DIFF. (verdict above it: 6 UNCLAIMED DRIFT(S) vs origin/main) |
| `python3 tests/env_drift.py --all e6494df9...` | 1 | the same line (6 UNCLAIMED DRIFT(S), the same six) |
| `python3 tests/physics_metamorphic.py` | 0 | ALL 38 PHYSICS METAMORPHIC ORACLES PASSED |
| `python3 tests/features_inputs.py` | 0 | ALL 400 FEATURE CHECKS (inputs) PASSED |
| `python3 tests/features_surface.py` | 0 | ALL 1460 FEATURE CHECKS (surface) PASSED |
| `python3 tests/entities.py` | 0 | ALL 3501 ENTITY CHECKS PASSED |
| `python3 tests/structure.py` | not kept (piped) | STRUCTURE RATCHET PASSED |
| `python3 tests/features.py` | 1 | AttributeError: 'dict' object has no attribute 'heat_pump_power_entity' |
| the same at the base | 0 | ALL 6440 FEATURE CHECKS PASSED |
| the same at b6c476d2ee, the commit before the head | 1 | AttributeError: 'types.SimpleNamespace' object has no attribute 'params' |
| the same at the head, both stops taken out of the way on a copy | 1 | 3 of 6440 FEATURE CHECKS FAILED |

Every reproduction ended with 0 at both ends (`out/rc.txt`). `VERSION`, the manifest and the release notes are untouched. The head merges into `origin/main` (5f85c2f174) without a conflict.

Mutants: 30 of the repairs, each in its own copy against `guard_pins.py`; the unmutated copy is green (`out/mut-pins.txt`). 23 turn a pin red. "Store draws not frozen" and "no anchor on load" are caught by `features_model.py` instead. Findings 4, 5 and 6 are the other four. The last is the repair of finding 1, which stays green there as it should.

## Not covered

- `tests/golden.py`, `tests/stress.py`, the card and the full gate.
- The closed loop with a pump sensor over 36 h was not run again; the heat review's figures for it stand for the older head.
- The solve cost was taken beside other work, on one house, not on a Pi.
- Three or more zone groups with a hybrid source; the texts and the closeout tool of f00b78feaf beyond the fixtures.
- The survivors of findings 4 and 6 were judged by three scripts; `features.py` was not run on them.
- The red history of the branch's checks was not read here.
- The harnesses named in "New findings" are this reviewer's own.
