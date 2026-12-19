R11-OUTSIDE-COP-SOURCE-CARD. Outside feedback on pull request 4013 by rasenschachmatt (comment of 2026-12-06 23:32Z, release 10.2.1 with a performance map entered): with a map in force the install still showed COP learning, read as contradicting a COP interpolated from the map. Carry 0 of this group holds that task, and this pull request builds both of its parts:

1. **Learning off is no wait.** `Learning Observed COP` (`ObservedCOPSensor`, `custom_components/heatpump_optimizer/sensor.py`) reads the learner's own off code (`cop_refusal` = `cop_learning_off`, published every cycle while `learns_cop` is false): it waits for nothing, is available, shows no latch from before the switch, and states the switch as `last_refusal`. At the base it stayed unavailable forever on every meter class except heat-metered (`## Null control`). `Learning Estimated COP` (`CurrentCOPSensor`) already publishes `compute_cop` at the effective outdoor reading under the active law (the map at the configured scale while learning is off) and never waits: unchanged. On the card, a sensor that waits for nothing leaves the "Still learning" section (`healthWaiting`), so no COP row sits there while learning is off.
2. **The card reads `cop.basis`.** `copState` (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`) reads the `basis` key `ModelStatusSensor` publishes under a map (from `cop_law.basis_view`). Under a map with learning off the COP row is the map's stated reading at its scale (`health.model_cop_map`, `health.cop_map_fixed`) and never a wait. With learning on, every reading (alarm, not measurable, estimated inputs, heat metered, COP sensor, watched, unwatched) appends `health.cop_map_learns`: a map is in force and what is learned is one correction factor on it, the COP scale. A standing alarm still reads as the alarm with learning off. All six languages the card carries include the keys: `en`, `sv`, `de`, `fi`, `nb`, and `da`. The nameplate law (`basis` absent) and any basis other than `map` take the unchanged path, `copReading`.

Alternatives considered and rejected:
- Hiding the learning row in the card only while the sensor remains unavailable: rejected because Home Assistant still sees an unavailable sensor waiting forever.
- Keeping the latched COP as the sensor's state while learning is off: rejected because on unmeasurable/estimated installs (`not_measurable`, `estimated_inputs`, `sensor_estimate`) the latch is a vendor estimate that the wait previously hid.
- Publishing the modelled COP as the observed sensor's state: rejected because an observed sensor should not report a modelled value.

## Head

`ede9e0a22793fa4f4870e291075220e83b12cda7` advances `13e4b9d8f3492b9113fda8a3738b131e65c8a449` (merging authored code head `d159cc6dbdf5e840a30ce510c9e254a29e3efbe5`) via automatic `ci: merge main` commits (`c7ccc2db40`, `3931b9a905`, `ede9e0a227`) onto merge base `6c144025f8a133b7da92805306946a22d2fdd83a`.

`d159cc6dbdf5e840a30ce510c9e254a29e3efbe5` (repair commit on top of `9f004dee5bbb2884d492edba2656bc4a1a4b98d7`, which cleanly merges `origin/main` `a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9` onto PR head `274c1e11d855904dd967f0f374c84718f06f205a` using `claimnotes` and `ledger_merge`). `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `origin/main`. `git merge-tree --write-tree origin/main HEAD` against current `origin/main` (`f1c05f911444d9e4cd5a466d23ede937b2b6baa2`, which only added nightly mutation pins and `tests/mutation_survivors.json` entries) produces tree `76729fcf7d6dd7216c2339e26cbb4a1267f65a95` with zero conflicts.

Repair changes in `d159cc6dbdf5e840a30ce510c9e254a29e3efbe5` against `a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9...HEAD`:
1. `custom_components/heatpump_optimizer/sensor.py`: replaced `CONF_COP_SCALE: data.get(CONF_COP_SCALE)` in `ObservedCOPSensor.extra_state_attributes` with `"cop_scale": data.get("cop_scale")` (matching the coordinator payload key and `ModelStatusSensor` in the same file) and dropped the unused `CONF_COP_SCALE` import, clearing `tests/entities.py` `STRAY [('sensor.py', 'extra_state_attributes', 'CONF_COP_SCALE')]`. Alternatives rejected: `_EC_DISPOSITIONS` entry would suppress genuine `EntryConfig.cop_scale` mapping reads in other `extra_state_attributes` methods; restoring a local `_cop` alias hides a payload read by aliasing.
2. `tests/card.mjs` and `tests/features_surface.py`: split the two new >40-word comment sentences into sentences <=40 words each, clearing `tests/comment_ratchet.py`.
3. `tests/mutation_ledger/killed_by/sensor.py/ObservedCOPSensor._waiting_for.GUARD_OFF.15ea6d70.json`: pinned `sensor.py:1782 GUARD_OFF` (`killed_by: tests/features_surface.py`).
4. `tests/structure_budgets.json`: ran `python3 tests/structure.py --record`, lowering `module_excess_loc` from `21592` to `21590` (`-1` from dropping the `_cop` local and `-1` from dropping the unused `CONF_COP_SCALE` import, with `recorded_at` updated to `a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9`; reason stated in commit message).

## D12 combination matrix

Axes reached: COP source, meter class, and DHW, derived from the read sets of both changed readers:
- `copState` / `copReading` (`awk '/^function copState\(cop\)/,/^\/\*\* "What the model has learned"/' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | grep -oE '\bc\.[a-z_]+' | sort -u`): `c.alarm`, `c.basis`, `c.cop_observability`, `c.cop_refusal`, `c.scale`, `c.watched_buckets`.
- `ObservedCOPSensor` (`awk '/^class ObservedCOPSensor/,/^# ----/' custom_components/heatpump_optimizer/sensor.py | grep -oE 'data\.get\("[a-z_]+"' | sort -u`): `cop_observability`, `cop_refusal`, `cop_samples`, `cop_scale`, `defrost_buckets`, `defrost_derate`, `defrost_samples`, `measured_cop_at`, `measured_power_available`, `outdoor_temperature` (plus `measured_cop` via `super().native_value`). Neither reader reads buffer, secondary-heat, mixing-valve, emitter, zone, or cooling keys.

| COP source | meter | DHW | card COP row | observed-COP sensor | pinned by |
|---|---|---|---|---|---|
| nameplate (`basis` absent), learning on | none; electric only; heat metered; estimated inputs; COP sensor; COP-sensor estimate; unwatched | tank | unchanged | unchanged | `tests/card.mjs` (`COP-SOURCE-CARD: null control ...`); `tests/features_surface.py` (`null control: ...`) |
| nameplate, learning off | any | tank | unchanged (`health.cop_reason_cop_learning_off`) | waits for nothing, no latch, `last_refusal` `cop_learning_off` | `tests/card.mjs` (`null control ...`); `tests/features_surface.py` (`with COP learning off ...`) |
| map, learning on | all seven above, plus alarm | tank | reading + `health.cop_map_learns` (6 languages) | unchanged | `tests/card.mjs` (`with learning on under a map ...` x6, `under a map an alarm stays an alarm ...`) |
| map, learning off | all seven above | tank | `health.model_cop_map` at scale + `health.cop_map_fixed` (6 languages); none under Still learning | waits for nothing, no latch | `tests/card.mjs` (`with learning off under a map ...` x6, `learning off leaves no COP row under Still learning ...`); `tests/features_surface.py` |
| map, learning off, standing alarm | watched | tank | standing alarm | n/a | `tests/card.mjs` (`under a map with learning off a standing alarm still reads as the alarm`) |
| map, learning on and off | watched; unwatched | none (no tank) | same as with tank | not read (no DHW key read) | `tests/card.mjs` (`DHW none and a tank read the same map COP row, learning off and on`) |

## Mutation proof

Card (`git archive HEAD` copies with one mutation per run, verified with `PYTHONPATH=tests/hastub python3 tests/plan_view.py && NODE_OPTIONS="--max-old-space-size=4096" node tests/card.mjs` at `d159cc6dbdf5`):
- `if (c.basis !== "map") return copReading(c);` -> `if (true) return copReading(c);` (`basis_gate`): `rc=1 cop_source_card_fails=14 (14 CARD CHECK(S) FAILED)`
- `if (c.cop_refusal === "cop_learning_off" && !c.alarm) {` -> `if (false) {` (`off_branch`): `rc=1 cop_source_card_fails=7 (7 CARD CHECK(S) FAILED)`
- `if (c.cop_refusal === "cop_learning_off" && !c.alarm) {` -> `if (c.cop_refusal === "cop_learning_off") {` (`alarm_guard`): `rc=1 cop_source_card_fails=1 (1 CARD CHECK(S) FAILED)`
- `return { ...s, reason: [s.reason, L("health.cop_map_learns")].join(" ") };` -> `return { ...s, reason: s.reason };` (`learns_words`): `rc=1 cop_source_card_fails=8 (8 CARD CHECK(S) FAILED)`
- `value: scale === null ? "—" : L("health.model_cop_map", { v: scale.toFixed(2) }),` -> `value: "—",` (`fixed_value`): `rc=1 cop_source_card_fails=6 (6 CARD CHECK(S) FAILED)`

Sensor (`python3 tools/audit/seat/mutant_run.py --probe --diff a4dd3e429c...HEAD --cmd "env PYTHONPATH=tests/hastub python3 tests/features_surface.py"` at `d159cc6dbdf5`, covering all 6 mutants from `mutant_run.py --diff a4dd3e429c...HEAD --list`):
- `PROOF custom_components/heatpump_optimizer/sensor.py:27 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sensor.py:1777 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sensor.py:1782 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sensor.py:1783 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sensor.py:1803 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`ADVISORY rule C`: adjacent untouched statement in `extra_state_attributes`)
- `PROOF custom_components/heatpump_optimizer/sensor.py:1805 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

## Null control

- Sensor (`ObservedCOPSensor` instantiated across meter classes under `cop_refusal='cop_learning_off'` vs `draw_off_ask` control at `d159cc6dbdf5`): all six `cop_learning_off` meter classes (`not_measurable`, `electric_only`, `heat_metered`, `estimated_inputs`, `sensor`, `sensor_estimate`) evaluate `(available, native_value, waiting_for, last_refusal)` to `(True, None, None, 'cop_learning_off')`, while `learner_refusal_null_ctrl` (`cop_refusal='draw_off_ask'`, `measured_cop=2.4`) evaluates `(False, 2.4, 'heat_meter', 'draw_off_ask')` on `electric_only` and `'measured_power_entity'` on `none` (with `extra_state_attributes` publishing `"cop_scale"`). Pinned in `tests/features_surface.py` (`ALL 690 FEATURE CHECKS (surface) PASSED`).
- Card at merge base (`git archive a4dd3e429c` with HEAD `tests/card.mjs` and `tests/plan_view.py`): `rc=1 cop_source_card_fails=14 (14 CARD CHECK(S) FAILED)`, with the 3 non-map/alarm controls passing; at `d159cc6dbdf5`: `ALL CARD CHECKS PASSED` (17 `COP-SOURCE-CARD` checks).
- Nameplate install & drift: `NODE_OPTIONS="--max-old-space-size=4096" node tests/card_drift.mjs` prints `identical in all 50 states`; `python3 tests/env_drift.py` prints `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 5 committed fixture(s)`; `PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=a4dd3e429c python3 tests/golden.py` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against a4dd3e429c` and `NO STALE FIXTURE: 56 committed fixture(s)`.

## Figures

All measured at `d159cc6dbdf5` against merge base `a4dd3e429c` (with `origin/main` at `f1c05f9114`, measured 2026-12-14T05:36Z UTC):
- `python3 tests/comment_ratchet.py`: `RESULT base=a4dd3e429c2b files=229 long_units_base=2262 long_units_head=2262`, `comment_ratchet: OK`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`.
- Verbatim `_ec_mapping_reads` AST census extracted from `tests/entities.py` (`3722-3727`, `5247-5337`) over `custom_components/heatpump_optimizer/*.py`: `hits: 288`, `STRAY: []`, `STALE: []`, `UNCLASSIFIED: []`, `RESIDUAL-STALE: []`. Full `tests/entities.py` is recorded at `2481.5s` in `tests/closures.json` and left to CI.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`module_excess_loc=21590 <= 21590`, re-recorded down from `21592` at `a4dd3e429c2b`).
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_surface.py`: `PIN KILLED: 1 pinned, 0 left unpinned` (`sensor.py:1782 GUARD_OFF` killed by `tests/features_surface.py`; null control `sensor.py:67 NULL_COMMENT survived tests/features_surface.py`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a4dd3e429c2b`.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 690 FEATURE CHECKS (surface) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py && NODE_OPTIONS="--max-old-space-size=4096" node tests/card.mjs`: `ALL CARD CHECKS PASSED` (17 `COP-SOURCE-CARD` checks).
- `python3 tests/closure.py select --diff a4dd3e429c`: `MODE: SCOPED -- 22 script(s) run, 19 scoped out`. Passed locally: `tests/arch_score_head.py` (18), `tests/block_duty.py` (282), `tests/card.mjs`, `tests/card_drift.mjs` (50 states), `tests/config_flow_steps.py` (891), `tests/deployment_shape.py`, `tests/doc_claims.py` (473), `tests/env_drift.py` (5 scenarios), `tests/features_model.py` (185), `tests/features_surface.py` (690), `tests/finite_boundary.py` (136), `tests/golden.py` (56 scenarios against `a4dd3e429c`), `tests/guard_pins.py` (602), `tests/manual_plan.py` (144), `tests/plan_view.py`, `tests/structure.py`, `tests/typing_ruler.py` (9 + 12 source), `tests/wood_advisor.py` (28). Left to CI by `tests/closures.json` runtime: `tests/entities.py` (`2481.5s`), `tests/features.py` (`1439.4s`), `tests/features_plan.py` (`518.3s`), `tests/harness_headers.py` (`216.5s`).
- `node tools/policy/brief_lint.mjs`: 0 error(s).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tools/audit/archscore/score.py --diff a4dd3e429c`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/audit/seat/replay_draws.py interleave --pre <f1c05f9114> --post <d159cc6dbdf5> --pairs 2` on `tests/replay/synthetic-dhw-only.json`: `pair 1 pre 2.5507 post 2.2599`, `pair 2 post 2.7864 pre 2.7011`, `medians pre 2.6259 post 2.5232; post/pre 0.9609`.

## Red checks

Owed red checks (`python3 tools/audit/seat/merge_train.py owed-reds`) across runs `49148186988` (`2002990e68`), `49148187287` (`2002990e68`), `49164215253` (`2002990e68`), `49164822884` (`e463ff1607`), and `49178360000` (`274c1e11d8`):

- `tests / fast (3.14, 1/4)` (runs `49148187287`, `49164822884`, `49178360000`): failed `tests/entities.py` (`1 of 3084 ENTITY CHECKS FAILED`) on `STRAY [('sensor.py', 'extra_state_attributes', 'CONF_COP_SCALE')]` (`hits=289`) after `a953a5af9a` inlined `_cop = CONF_COP_SCALE` to `CONF_COP_SCALE: data.get(CONF_COP_SCALE)`. Fixed by reading the payload key `"cop_scale": data.get("cop_scale")` and removing the unused `CONF_COP_SCALE` import; `_ec_mapping_reads` now reports `STRAY: []` (`hits=288`). Cheaper detector: `_ec_mapping_reads` inside `tests/entities.py` is already the AST detector for mapping reads in migrated modules; running a duplicate AST check in `ci_predict.py` is not owed here while `tests/entities.py` (`case_select.py`) enforces it, and this repair leaves `STRAY` empty.
- `tests / fast (3.14, 3/4)` (runs `49148187287`, `49164822884`, `49178360000`): failed `tests/doc_claims.py` (`1 of 473 checks FAILED`) on `tests/comment_ratchet.py` (`REFUSE tests/card.mjs: long units 0 -> 1`, `REFUSE tests/features_surface.py: long units 0 -> 1`). Fixed by splitting the two >40-word comment sentences; `tests/comment_ratchet.py` (`OK`) and `tests/doc_claims.py` (`ALL 473 checks PASSED`) now pass. Cheaper detector: `python3 tests/comment_ratchet.py` (~1s) already exists and was verified before handoff, so no new detector is owed.
- `tests / fast (3.14, 4/4)` (run `49178360000`): failed two checks:
  1. `tests/structure.py`: `gain module_excess_loc 21591 (budget 21592, -1; not yet recorded)` after merging `cd24b20638`. Fixed by removing the unused `CONF_COP_SCALE` import (`21592 -> 21590`) and running `python3 tests/structure.py --record` (`STRUCTURE RATCHET PASSED`). Cheaper detector: `python3 tests/structure.py` (~26s) and `tools/pr/ci_predict.py` already flag unrecorded budget gains, so no new detector is owed.
  2. `tests/features_model.py` (`2 of 185 FEATURE CHECKS (MODEL SEAM) FAILED`, `R11-NIGHTLY-COLD-RANK P1`, `max |priced - published coil read| 1.1728 K`, `max |credited - applied| 0.009930 kW`): inherited from merge base `cd24b20638` (main run `49178236387` also failed `tests / fast (3.14, 4/4)`), untouched by this PR's sensor/card diff. Cleared by merging `origin/main` `a4dd3e429c` (`94b29e2557` passed on main in `49185938663`) and verified `tests/features_model.py`: `ALL 185 FEATURE CHECKS (MODEL SEAM) PASSED`. Cheaper detector: `tests/features_model.py` already runs in scoped fast checks; the failure belonged to base `cd24b20638` on `main`, so no countermeasure in this PR is owed.
- `tests / mutation` (runs `49148187287`, `49164822884`, `49178360000`): failed on `ADDED UNPINNED custom_components/heatpump_optimizer/sensor.py:1783 GUARD_OFF: if data.get("cop_refusal") == COP_REFUSED_LEARNING_OFF:` (`482` vs `481` at ratchet base). Fixed by pinning `ObservedCOPSensor._waiting_for.GUARD_OFF.15ea6d70.json` (`killed_by: tests/features_surface.py`) at line 1782 via `tests/mutation_table.py --pin-killed`. Cheaper detector: `tools/pr/ci_predict.py` already predicts unpinned diff sites statically in seconds before push, so no new detector is owed.
- `gate` (runs `49148186988`, `49148187287`, `49164215253`, `49164822884`, `49178360000`): failed aggregating `tests / fast (3.14, 1/4)`, `(3/4)`, `(4/4)` (at `49178360000`), and `tests / mutation` (`49148186988` and `49164215253` were edit-event gate runs reading `2002990e68`'s failed code checks in `49148187287`). No cause of its own.

Non-owed checks (not in `merge_train.py owed-reds`):
- `tests / mutation-autofix` (runs `49148187287`, `49164822884`, `49178360000`): failed `AUTOFIX: skip-measure-failed` because `tests / mutation` exited 1 on the unpinned `GUARD_OFF` site; cleared by pinning `ObservedCOPSensor._waiting_for.GUARD_OFF` above.
- `tests / replay` (runs `49148187287`, `49164822884`, `49178360000`): failed `synthetic-dhw-only.json: cycle_cost` (`cpu_ratio 2.555 > 2.38` and `loop_cpu_ratio 0.1601 > 0.1527` in `49148187287`; `cpu_ratio 2.464 > 2.022` in `49164822884`; `cpu_ratio 2.398 > 2.38` in `49178360000`). Unrelated to this PR's card/ObservedCOPSensor changes (`replay_draws.py interleave --pairs 2` against `f1c05f9114` measured `medians pre 2.6259 post 2.5232; post/pre 0.9609`).

## Unpinned sites

none (`custom_components/heatpump_optimizer/sensor.py:1782 GUARD_OFF` pinned in `tests/mutation_ledger/killed_by/sensor.py/ObservedCOPSensor._waiting_for.GUARD_OFF.15ea6d70.json`, killed by `tests/features_surface.py`).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
