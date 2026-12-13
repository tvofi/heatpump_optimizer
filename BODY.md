R11-OUTSIDE-COP-SOURCE-CARD. Outside feedback on pull request 4013 by rasenschachmatt (comment of 2026-12-06 23:32Z, release 10.2.1 with a performance map entered): with a map in force the install still showed COP learning, read as contradicting a COP interpolated from the map. Carry 0 of this group holds that task, and this pull request builds both of its parts, each re-measured at the merge base `e5dc864180`:

1. **Learning off is no wait.** `Learning Observed COP` (`ObservedCOPSensor`, `sensor.py`) now reads the learner's own off code (`cop_refusal` = `cop_learning_off`, published every cycle by `_learn_measured_cop` while `learns_cop` is false, #4002): it waits for nothing, is available, shows no latch from before the switch, and states the switch as `last_refusal`. At the base it stayed unavailable forever on every meter class but heat-metered (rows in ## Null control). `Learning Estimated COP` (`CurrentCOPSensor`) already publishes `compute_cop` at the effective outdoor reading, which is the law in force (the map at the configured scale while learning is off) and never waits: unchanged. On the card, a sensor that waits for nothing leaves the "Still learning" section (`healthWaiting`), so no COP row sits there while learning is off.
2. **The card reads `cop.basis`.** `copState` (`heatpump-optimizer-card.js`) now reads the `basis` key `ModelStatusSensor` publishes under a map (from `cop_law.basis_view`). Under a map with learning off the COP row is the map's stated reading at its scale (`health.model_cop_map`, `health.cop_map_fixed`) and never a wait. With learning on, every reading (alarm, not measurable, estimated inputs, heat metered, COP sensor, watched, unwatched) adds `health.cop_map_learns`: a map is in force and what is learned is one correction factor on it, the COP scale. A standing alarm still reads as the alarm with learning off. The words are in every language the card carries at the fork: en, sv, de, fi, nb and da. The nameplate law (`basis` absent) and any basis other than `map` go through the unchanged path, now named `copReading`.

`ModelStatusSensor` and `cop_law.basis_view` are unchanged. `sensor.py` lies outside the roster's file list for this group (card and `tests/card.mjs`), but the carry's part (1) names both sensors, and only the observed-COP sensor's own wait can end it.

Alternatives considered, and why each lost:
- Hide the learning row in the card only, while the sensor stays unavailable. Lost: the sensor would still wait forever in Home Assistant, which the carry refuses.
- Keep the latched COP as the sensor's state while learning is off. Lost: on an install that cannot measure COP (`not_measurable`, `estimated_inputs`) the latch is a vendor estimate, and the existing gate hides it only by waiting. With the wait gone, showing the latch would publish that estimate as a measurement.
- Publish the modelled COP as the observed sensor's state. Lost: that would be a modelled value under an "observed" name.

## Head

Repair over `2002990e68daf6366bcc1738d538adaa8a83ad30` (still the PR head by the pulls API at 2026-12-13T20:55Z) for the owed reds at that head, nothing wider. The repair head is `c8c0edb01caaacef6e4bda464a2a454bde5c8483`: three commits over `2002990e`, measured against the merge base `fdd6a273a1afb2b0e45aa914144be618a33c3084` (the PR's own merged main; origin/main read `5d7d53fc11` at 2026-12-13T21:32Z, and `git merge-tree --write-tree origin/main HEAD` reports no conflict, so no merge was made):

1. `tests / fast (3.14, 1/4)`, `tests/entities.py` STRAY `('sensor.py', 'extra_state_attributes', 'CONF_COP_SCALE')`: the PR had inlined main's `_cop = CONF_COP_SCALE` local, the spelling main used only so that the entry-config census did not read the payload read as an entry read. The read is of the coordinator payload, which `coordinator.py` writes under the literal `"cop_scale"`, and which `ModelStatusSensor`'s `cop` attribute in the same file already reads as `data.get("cop_scale")`. The attribute now reads `"cop_scale": data.get("cop_scale")`, and the unused `CONF_COP_SCALE` import goes. Alternatives: a `_EC_DISPOSITIONS` entry lost, because its key `(sensor.py, extra_state_attributes, CONF_COP_SCALE)` also matches a real entry read of `cop_scale` (`EntryConfig.cop_scale` exists) in any other `extra_state_attributes` of `sensor.py` (fixer.md step 14). Restoring the alias lost, because it hides a payload read from the census by renaming it. The published attribute name and value are unchanged.
2. `tests / fast (3.14, 3/4)`, `tests/doc_claims.py` comment ratchet: the two new comments in `tests/card.mjs` and `tests/features_surface.py` are split into sentences of at most 40 words, with the same content.
3. `tests / mutation`, `ADDED UNPINNED sensor.py:1783 GUARD_OFF` (line 1782 after the import line goes): `mutation-autofix` concluded `skip-measure-failed` and pushed nothing. See `## Unpinned sites`.
4. `structure.py --record`: `module_excess_loc` 21596 -> 21595 (the import line), reason in the commit message.

The `a3:roster`, `a3:orjson`, `a3:finite`, `a3:device_class_state_class` FAIL lines and the `AttributeError: 'FakeCoordinator' object has no attribute 'entry'` traceback (boost.py `_store`) in the 1/4 log are not caused by this PR. Each `FAIL a3:*` line is a self-test's planted negative, followed by its `ok … fails …` line, and the traceback is logged by a held save that `store.save_held` catches. The CI run's own tally was `1 of 3084 ENTITY CHECKS FAILED`, the STRAY alone. Locally at the repair head: `ALL 3084 ENTITY CHECKS PASSED`.

The rest of this section describes the head the repair builds on.

`2002990e68daf6366bcc1738d538adaa8a83ad30` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4282.md`. The authored code head is `819c6f5278c1a0e2c61e5466cede3c5fea1d8e37`.

`b151a6cd9e5948b59689243903675db35975f347` merges origin/main `fdd6a273a1` into the authored code head `819c6f5278c1a0e2c61e5466cede3c5fea1d8e37` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`819c6f5278c1a0e2c61e5466cede3c5fea1d8e37`, three commits over the merge base `e5dc864180498dc38d105172055287418fed6427` (origin/main when measured; origin/main read `2757ee47d5` at 2026-12-13T17:54Z, and `git merge-tree --write-tree origin/main HEAD` reports no conflict, so no merge was made). VERSION, the manifest version and the RELEASE_NOTES heading are untouched.

## D12 combination matrix

Axes reached: the COP source, the meter class and DHW. The rule that names them is the read set of the two changed readers. `copState`/`copReading` read `c.alarm c.basis c.cop_observability c.cop_refusal c.scale c.watched_buckets` (`awk '/^function copState\(cop\)/,/^\/\*\* "What the model has learned"/' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | grep -oE '\bc\.[a-z_]+' | sort -u`). `ObservedCOPSensor` reads `cop_observability cop_refusal cop_samples defrost_* measured_cop_at measured_power_available outdoor_temperature` and its payload `measured_cop` (`awk '/^class ObservedCOPSensor/,/^# ----/' custom_components/heatpump_optimizer/sensor.py | grep -oE 'data\.get\("[a-z_]+"' | sort -u`). Neither reads a buffer, secondary-heat, mixing-valve, control-surface, emitter, zone or cooling key, so those axes are unreached: no input on them reaches either reader.

| COP source | meter | DHW | card COP row | observed-COP sensor | pinned by |
|---|---|---|---|---|---|
| nameplate (`basis` absent), learning on | none; electric only; heat metered; estimated inputs; COP sensor; COP-sensor estimate; unwatched | tank | unchanged | unchanged | card: `COP-SOURCE-CARD: null control …`; features_surface: `null control: with the learner on …` |
| nameplate, learning off | any | tank | unchanged words (`health.cop_reason_cop_learning_off`) | waits for nothing, no latch, `last_refusal` `cop_learning_off` | card: `null control …` (its last row); features_surface: `with COP learning off …` |
| map, learning on | the seven above, plus an alarm | tank | the row's own reading + `health.cop_map_learns`, in all 6 languages | unchanged | card: `with learning on under a map every meter row …` (×6 languages), `under a map an alarm stays an alarm …` |
| map, learning off | the seven above | tank | `health.model_cop_map` at the scale + `health.cop_map_fixed`, in all 6 languages; no row under Still learning | waits for nothing, no latch | card: `with learning off under a map every meter row …` (×6), `learning off leaves no COP row under Still learning …`; features_surface: `with COP learning off …` |
| map, learning off, standing alarm | watched | tank | the alarm | n/a | card: `under a map with learning off a standing alarm still reads as the alarm` |
| map, learning on and off | watched; unwatched | none (no tank: DHW plan absent, `dhw: false`, no `tank_cooling`) | same as with a tank | not read: the sensor reads no DHW key | card: `DHW none and a tank read the same map COP row, learning off and on` |

The observed-COP sensor as a COP source covers two rows: `cop_observability` `sensor` (the COP sensor) and `sensor_estimate` (the COP sensor marked as the pump's own estimate). Both sit in the card's meter rows and in the sensor's learning-off and null-control rows.

## Mutation proof

Card (hand mutants: the card is JavaScript, outside `mutant_run.py`'s draw). Each one is applied in a `git archive` copy of the head, and `tests/card.mjs` is run there (`$HOME/mut/js_mutants.sh`, scratch):
- `if (c.basis !== "map") return copReading(c);` -> `if (true) …` (no map reading at all): `JSMUTANT basis_gate rc=1 cop_source_card_fails=14 KILLED`
- the learning-off branch `if (c.cop_refusal === "cop_learning_off" && !c.alarm) {` -> `if (false) {` (the fix for part 1 reverted): `JSMUTANT off_branch rc=1 cop_source_card_fails=7 KILLED`
- the same line without `&& !c.alarm` (a standing alarm is masked): `JSMUTANT alarm_guard rc=1 cop_source_card_fails=1 KILLED`
- `reason: [s.reason, L("health.cop_map_learns")].join(" ")` -> `reason: s.reason` (the fix for part 2 reverted): `JSMUTANT learns_words rc=1 cop_source_card_fails=8 KILLED`
- the stated value `L("health.model_cop_map", …)` -> `"—"` (learning off as a dash): `JSMUTANT fixed_value rc=1 cop_source_card_fails=6 KILLED`

Each count is the number of `FAIL  COP-SOURCE-CARD` lines in that run. Every kill fails a check that names the behaviour the line exists for.

Sensor (`mutant_run.py --probe --diff fdd6a273a1...HEAD --mutant '<file>:<line> <OP>' --cmd 'python3 tests/features_surface.py'`, `PYTHONPATH=tests/hastub`), re-taken at the repair head, where every line past the removed import sits one lower than at `2002990e`:
- `PROOF custom_components/heatpump_optimizer/sensor.py:1782 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (the learning-off guard in `_waiting_for`)
- `PROOF custom_components/heatpump_optimizer/sensor.py:1783 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (its `return None`)
- `PROOF custom_components/heatpump_optimizer/sensor.py:1777 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`native_value`'s learning-off return; the null-control row's heat-metered latch kills it)
- `PROOF custom_components/heatpump_optimizer/sensor.py:1805 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (the attribute's payload read, reverted to main's `_cop: data.get(_cop),`)
- `PROOF custom_components/heatpump_optimizer/sensor.py:1803 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sensor.py:27 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (the import)

`mutant_run.py --list --diff e5dc864180...HEAD` draws exactly these six mutants on the production `.py` lines, and every one is above. An earlier pass with `tests/entities.py` as the killing check was VACUOUS by rule A, because the check was a scratch slice and not a tracked file. `tests/entities.py` itself is recorded at 2481 s with rc 1 (`tests/closures.json` `recorded`), so the check moved to `tests/features_surface.py` (61 s), whose closure holds `sensor.py`.

## Null control

- Sensor at the base: the head's check, run as a slice of the earlier `tests/entities.py` placement against the base `sensor.py`, read `{'none': (False, None, 'measured_power_entity', 'cop_learning_off'), 'electric_only': (False, 2.4, 'heat_meter', 'cop_learning_off'), 'heat_metered': (True, 2.4, None, 'cop_learning_off'), 'estimated_inputs': (False, 2.4, 'metered_inputs', 'cop_learning_off'), 'no_sample_yet': (False, None, 'first_cop_sample', 'cop_learning_off')}` as (available, state, waiting_for, last_refusal). That is the perpetual wait the carry names. At the head every row reads `(True, None, None, 'cop_learning_off')`. The same rows with a learner refusal (`draw_off_ask`) read as at the base (features_surface `null control: …`).
- Card at the base: the head's `tests/card.mjs` against the base card reads `14 CARD CHECK(S) FAILED`, every one a `COP-SOURCE-CARD` behaviour check. Three pass at the base, as they must: the nameplate null control, the Still-learning row with a non-waiting sensor, and the standing alarm with learning off. At the head: `ALL CARD CHECKS PASSED`.
- Nameplate install (no `basis`): `copState` returns `copReading(c)` before reading anything else, and `copReading`'s body is the base `copState` less its first line, `const c = cop || {};`, which `copState` now runs before the call (`git diff e5dc864180 -- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` shows no removed line in that function). Measured: `card_drift.mjs` reads `identical in all 50 states`, and `golden.py` reads no unclaimed drift over 56 scenarios against the merge base. No claim file is touched.

## Figures

Repair figures, taken at `c8c0edb01c` against the merge base `fdd6a273a1`, 2026-12-13 20:55Z to 21:45Z UTC, `PYTHONPATH=tests/hastub`:
- `python3 tests/entities.py`: `ALL 3084 ENTITY CHECKS PASSED`, its census line `ok   no migrated module reads a key off a mapping outside a dispositioned site …`. The control is CI at `2002990e`: `1 of 3084 ENTITY CHECKS FAILED`, STRAY as quoted.
- `python3 tests/doc_claims.py`: `ALL 473 checks PASSED`. The control is CI at `2002990e`: `1 of 473 checks FAILED`, the comment ratchet `REFUSE tests/card.mjs: long units 0 -> 1` and `REFUSE tests/features_surface.py: long units 0 -> 1`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `484 unpinned site(s) … 483 at the ratchet base`, then `PIN KILLED: 1 pinned, 0 left unpinned`. Null control: `sensor.py:67 NULL_COMMENT survived every driver`.
- `python3 tests/structure.py`: `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED` (`module_excess_loc`), re-recorded 21596 -> 21595.

- Scoped gate (`python3 tests/closure.py select --diff 2002990e68 --workdir $D`): `MODE: SCOPED -- 22 script(s) run, 19 scoped out`. Run locally for the repair, all rc 0: `features_surface.py` (`ALL 690 FEATURE CHECKS (surface) PASSED`), `plan_view.py` then `card.mjs` (`ALL CARD CHECKS PASSED`), `GOLDEN_MODE=drift GOLDEN_REF=fdd6a273a1 golden.py` (`NO UNCLAIMED DRIFT: 56 scenario(s) checked`, `NO STALE FIXTURE: 56 committed fixture(s)`), `guard_pins.py` (`ALL 602 GUARD PIN CHECKS PASSED`), `finite_boundary.py` (`ALL 136 FINITE BOUNDARY CHECKS PASSED`), plus `entities.py`, `doc_claims.py` and `structure.py` above. Left to CI, which is the authority: the other scoped scripts, `features.py` (1439 s recorded) and `features_plan.py` (518 s) among them.
- Round note's vacuous probe (`python3 /tmp/vp.py --repo . --head HEAD --base fdd6a273a1 --body BODY.md`): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)`.

The figures below this line were taken at `819c6f5278` and are not re-taken.

All taken at `819c6f5278` against the merge base `e5dc864180`, 2026-12-13 16:40Z to 17:55Z UTC, unless named.
- Card suite (`node tests/card.mjs`, after `PYTHONPATH=tests/hastub python3 tests/plan_view.py`): `ALL CARD CHECKS PASSED`, with 17 `COP-SOURCE-CARD` checks (`grep -c COP-SOURCE-CARD`). The same `tests/card.mjs` in a `git archive e5dc864180` tree: `14 CARD CHECK(S) FAILED`, all `COP-SOURCE-CARD`.
- Surface seam (`PYTHONPATH=tests/hastub python3 tests/features_surface.py`): `ALL 690 FEATURE CHECKS (surface) PASSED`.
- Features freeze (`python3 dev/audit/harnesses/features_freeze.py --check`): `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- Scoped gate (`python3 tests/closure.py select --diff e5dc864180 --workdir $D`): `MODE: SCOPED -- 22 script(s) run, 19 scoped out` (measured at `cd5caed19e`, whose diff still touched `tests/entities.py`). Run locally, all rc 0, `GOLDEN_MODE=drift GOLDEN_REF=e5dc864180`: `golden.py` (`NO UNCLAIMED DRIFT: 56 scenario(s) checked`, `NO STALE FIXTURE: 56 committed fixture(s)`), `env_drift.py`, `structure.py` (`STRUCTURE RATCHET PASSED`), `deployment_shape.py`, `guard_pins.py`, `manual_plan.py`, `wood_advisor.py`, `block_duty.py`, `features_model.py`, `config_flow_steps.py`, `typing_ruler.py`, `finite_boundary.py`, `card_drift.mjs` (`card_drift: identical in all 50 states`), `arch_score_head.py`, `plan_view.py`, `card.mjs`, `features_surface.py`. Left to CI by their recorded cost (`tests/closures.json` `recorded`): `entities.py` (2481 s), `features.py` (1439 s), `features_plan.py` (518 s), `doc_claims.py` (228 s), `harness_headers.py` (216 s).
- Structure (`python3 tests/structure.py`): `module_excess_loc` 21581 at the base reads `FAIL module_excess_loc 21592 > 21581 (+11)` with the first cut of the sensor change (the control). After the payment it reads 21580, re-recorded with `--record` (the reason is in commit `a953a5af9a`'s message). `sensor.py` changes by +11 and -12 lines (`git diff --stat e5dc864180 -- custom_components/heatpump_optimizer/sensor.py`).
- Architecture score (`python3 tools/audit/archscore/score.py --diff e5dc864180`): `Architecture score: dS +0.0000 NULL`.
- Learning-off sensor rows (`tests/features_surface.py`, the `R11-OUTSIDE-COP-SOURCE-CARD` section): 6 meter rows, every one `(True, None, None, 'cop_learning_off')` at the head. The base reading is in ## Null control.
- Round note's vacuous probe (`python3 /tmp/vp.py --repo . --head HEAD --base e5dc864180 --body BODY.md`, from `proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)`.
- Languages (`node -e` over `STRINGS`, the card's own table, which `tests/card.mjs` reads as `Object.keys(fn("STRINGS"))`): en, sv, de, fi, nb, da, each carrying `health.model_cop_map`, `health.cop_map_learns` and `health.cop_map_fixed`, which the per-language checks assert.

## Red checks

The owed reds at `2002990e` (`merge_train.py owed-reds`), each repaired by this head (see `## Head`):
- `tests / fast (3.14)`, shard 1/4: `tests/entities.py` STRAY `('sensor.py', 'extra_state_attributes', 'CONF_COP_SCALE')`. Repaired by the route change in `## Head` item 1. Cheaper detector: the census runs inside `tests/entities.py` (2481 s recorded), and no faster path exists for it. The census itself is the detector, so none is owed.
- `tests / fast (3.14)`, shard 3/4: `tests/doc_claims.py` comment ratchet on `tests/card.mjs` and `tests/features_surface.py`. Repaired by splitting the sentences. The ratchet ran in no local path before the push, so a cheaper detector existed. It is the 40-word check the coordinator's standing terms now require before every handoff (2026-12-09), so no new detector is owed.
- `tests / mutation`: `ADDED UNPINNED sensor.py:1783 GUARD_OFF`. Pinned in `tests/mutation_ledger/` by `mutation_table.py --pin-killed` (killed by `tests/features_surface.py`). `mutation-autofix` concluded `skip-measure-failed`.
- `gate`: aggregates the three above (`FAIL tests / fast (3.14, 1/4)`, `tests / fast (3.14, 3/4)`, `tests / mutation` in its log). No cause of its own.

Not owed and not touched here: `tests / replay` (not in the owed set) and `tests / mutation-autofix` (its `skip-measure-failed` is the bot reporting that it did not repair; the pin above is that repair).

## Unpinned sites

- `custom_components/heatpump_optimizer/sensor.py:1782 GUARD_OFF` (`1783` at `2002990e`): pinned in this head by `python3 tests/mutation_table.py --pin-killed --base origin/main` (`pinned … killed by tests/features_surface.py`); `PROOF` in `## Mutation proof`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

