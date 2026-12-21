Implements all 9 member issues in `R12-SEAM-actuation-release` (`#4398`, `#4399`, `#4400`, `#4406`, `#4407`, `#4409`, `#4412`, `#4499`, `#4589`) plus roll-ups `#4744` and `#4765` (and tracks R11 roll-up `#3749`, which is listed under R11 issues rather than `fixes[]` on `audit-r11-roster`), integrating the four prework branches (dropping `PREWORK.md`), reconciling the 11 stale `tests/mutation_ledger/killed_by/` pins (`dr-1`), updating `tests/entities.py` (`_R10_LOG_ALLOWED_BY_REASON` `80 -> 72` and `P6_SEED_DEFAULTS_DECLARED`), updating `docs/heat-curve.md` (`#4407` and `dr-8`), and recording four downward `tests/structure_budgets.json` improvements.

Closes #4398
Closes #4399
Closes #4400
Closes #4406
Closes #4407
Closes #4409
Closes #4412
Closes #4499
Closes #4589
Closes #4744
Closes #4765

Refs #3749.

### Summary of changes

- **`#4400` (`D16-k3-2`)**: keeps `Restorer.unread_value` and adds `is_entity: bool = True`; `off_restore._land` takes the writer callable and skips non-delivering entity targets (`inputs.delivers_to`) while staying armed and latched; `heat_curve._mqtt_restorer` passes `is_entity=False`; `pump_arbiter._write` splits `not delivers_to(state)` to `return not release`; `tests/features.py` updates 3 stand-ins in place (still 106,226 lines).
- **`#4406` (`D16-k2-4`)**: adds `HeatCurveState.send_failed` set in `_send` and consumed/cleared in `publish`, returning `sent and not failed` so failed boundary sends stay owed without churning healthy MQTT topics on non-exception declines.
- **`#4407` (`D16-k3-3`)**: adds `NOT_HELD_RETRY_S = 6 * 3600.0` for offset and persistent W3 latches, restores `misses` (and saves state) on raised persistent `_send`, and updates `docs/heat-curve.md` for both kinds.
- **`#4399` (`D16-k1-3`, `D16-k3-4`)**: adds `stale=True` to both `heat_curve.CONSUMER` and `heat_curve.MQTT_CONSUMER` `off_restore.register_consumer` calls; reconciles `docs/heat-curve.md` (`dr-8`).
- **`#4398` (`D16-k1-1`, `D16-k3-1`)**: extracts module-level `coordinator._async_hand_back` (mapped `core` in `tests/seam_map.json`), sets `actuated = True` after `await self._actuate_plan()`, and invokes `_async_hand_back` from `_async_update_data`'s `finally` when `not (actuated or self._entry_released)`.
- **`#4409` (`D16-k2-5`, `D16-k2-6`)**: assigns `held.step_pending = await self._async_step_tail()` in `_actuate_plan`, returns `True` on `_command_frequency` exception, returns `bool` (`valve.problem is not None`) from `_command_valve_target`, and returns `bool(pending or valve_pending)` from `_async_step_tail`.
- **`#4412` (`D16-k3-5`)**: sets `self._readings[entity_id] = (want, None)` on landed `DisinfectionSwitch._write` and removes `owned` immediately in `release` when `_write(..., "turn_off")` returns `True`.
- **`#4499` (`D1-k3-5`)**: routes `heat_curve.publish_ecl110_topics`, `pump_mode.write_mode`, `pump_arbiter.switch_supply`, `pump_arbiter._write`, `DisinfectionSwitch._write`, and `coordinator._command_frequency` failures through `log_latch.log_held` with recovery clears (preserving `ERROR` severity via `exc_info=err` for `dr-4`, clearing on `self.lost` drop for `dr-5`, removing unused `logging`/`_LOGGER` in `pump_mode.py`), and removes the 6 entries (8 sites) from `_R10_LOG_ALLOWED_BY_REASON` (`80 -> 72`, `59` keys, above the `>= 60` floor).
- **`#4589` (`D12-k2-2`, `D12-k3-3`)**: gates `heat_curve.publish` on `commanded(config)` (and `mode_off` without MQTT topics), sets `climate.py` and `HeatPumpActionSensor` `ecl110_*` values to `None` when unconfigured while preserving attribute keys (`dr-10`), narrows `ECL110DisplaceSensor._input_slots` to the 3 command slots while keeping `ECL110_TOPIC_SLOTS` intact for read-back, guards `update_ecl110_displace_state` with `heat_curve.commanded(ctx._config)`, and declares `ecl110_displace_command` and `ecl110_effective_displace` in `P6_SEED_DEFAULTS_DECLARED`.
- **`dr-1`**: removes the 11 stale `tests/mutation_ledger/killed_by/` pins whose source lines were replaced by `996bbb31a8` (commit `5dc17b4524`).

### Alternatives considered and why they lost

- Closing eagerly created coroutines in `off_restore._land` (`#4400`): guesses entity-vs-topic from `"."` in name; passing writer callable + `is_entity` avoids both.
- Tri-state return from `write_displace`/`write_persistent` or reading `heat_curve_write` latch (`#4406`): breaks bool callers or loops MQTT on W1 clears.
- Re-running `async_publish_current_action` from `step_pending` (`#4409`): spins during fault holds or churns healthy MQTT topics on entity-only raises.
- Adding `entry` to `publish_ecl110_topics` / `pump_mode.write_mode` (`#4499`): breaks direct callers; `owner=hass` with entity/topic-scoped keys matches `forget_held(self.hass)`.
- Deleting `ecl110_*` keys from `extra_state_attributes` (`#4589`): breaks public-API pin and golden fixtures; returning `None` preserves both.

### Notes retained from design `r2`

- `dr-2` (`coordinator.py:7517`): `_ecl110_current_displace` still mutates before `await heat_curve.publish(...)`; `_ecl110_view` preserves golden `0.0`.
- `dr-3` (`heat_curve.py:233`): `already_sent` residue when one arm took `Y` and the other failed before the plan returned to `X`.
- `dr-6` (`pump_arbiter.py:1635`, `off_restore.py:414-420`): `ROW` (`_write(release=True)`) and `_restore_key` `done == False` do not call `log_held` when an entity is deleted while armed.
- `dr-7` (`coordinator.py:7597,10582`): if a failed valve or frequency entity turns unavailable for one tick, `!delivers_to` returns `False` and clears `held.step_pending` until the next boundary.
- `dr-9` (`R12-SEAM-actuation-lifecycle`, `circulation.py:67-68`, `coordinator.py:4578,7558`, `tests/entities.py`): `circulation.command` bool return, `log_held`, propagation into `step_pending`, and removing `("circulation.py", "command"): 1` from `_R10_LOG_ALLOWED_BY_REASON` remain with `R12-SEAM-actuation-lifecycle`.
- `dr-11` (`tests/entities.py`): if `r12-seam-test-barriers` merges first, `_R10_LOG_ALLOWED_BY_REASON` moves `80 -> 84 -> 76` (still above the `>= 60` floor).
- Root cause: `tests/hastub`'s `FakeServices.async_call` delivers to unavailable entities, masking `#4400` in stub runs.
- Full CI runs remaining for `tests/features_plan.py`, `tests/entities.py`, `tests/doc_claims.py`, `tests/env_drift.py`, and `tests/features.py` (scoped gate reports 40 scripts to run, 4 skipped).

## Head

5dc17b452496859193a7abd94a53919f4c7574ec

(Base: `origin/main` merge-base `89df4c1b29d87e25e92ff3b0a435cff51c461535`; code commit `996bbb31a8`, downward structure record `9ae3c34692`, ledger reconciliation `5dc17b4524`.)

## Mutation proof

Tracked `mutant_run.py --probe --diff origin/main...HEAD` proofs at `9ae3c34692` (unchanged production/test code at `5dc17b4524`):

```text
PROOF custom_components/heatpump_optimizer/coordinator.py:6063 GUARD_OFF: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1648 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2012 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_mode.py:381 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/disinfection.py:204 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/off_restore.py:356 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1633 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:392 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

Additional targeted mutant kills in `git archive HEAD` copies (using the matching test blocks extracted from `tests/features_model.py` and `tests/features_plan.py` plus full `tests/features_actuation.py`):

- `heat_curve.py` `_decide` `>= NOT_HELD_RETRY_S` -> `> NOT_HELD_RETRY_S`: `rc=1 fails=1` (`and is resent at exactly NOT_HELD_RETRY_S`).
- `heat_curve.py` `_write_persistent_target` `< NOT_HELD_RETRY_S` -> `<= NOT_HELD_RETRY_S`: `rc=1 fails=1` (`and at exactly NOT_HELD_RETRY_S the latched 24 is resent`).
- `heat_curve.py` `_write_persistent_target` drop `state["misses"] = misses`: `rc=1 fails=1` (`two raised service calls count no miss`).
- `heat_curve.py` `CONSUMER` drop `stale=True`: `rc=1 fails=1` (`stale=([], ['0'])`).
- `heat_curve.py` `MQTT_CONSUMER` drop `stale=True`: `rc=1 fails=1` (`stale=([0], [])`).
- `heat_curve.py` `publish` `sent = sent and not failed` -> `sent = True`: `rc=1 fails=1` (boundary retry check).
- `heat_curve.py` `publish` drop `not commanded(config)`: `rc=1 fails=1` (`#4589` check).
- `heat_curve.py` `publish_ecl110_topics` owner `hass` -> `None`: `rc=1 fails=1` (`#4499` check).
- `coordinator.py` `_actuate_plan` drop `held.step_pending =`: `rc=1 fails=1` (`#4409` freq check).
- `coordinator.py` `_async_step_tail` `pending or valve_pending` -> `pending`: `rc=1 fails=1` (`(False, False)`).
- `coordinator.py` `_command_frequency` `log_held(...)` -> `_LOGGER.error(...)`: `rc=1 fails=1` (`#4499 dr-4` check).
- `coordinator.py` `_update_current_state` drop `and heat_curve.commanded(ctx._config)`: `rc=1 fails=1` (`off=3.0 on=3.0`).
- `climate.py` `has_curve = ...` -> `has_curve = True`: `rc=1 fails=1` (`#4589` check).
- `sensor.py` `HeatPumpActionSensor` drop `if heat_curve.commanded(...) else None`: `rc=1 fails=1` (`#4589` check).
- `disinfection.py` `_write` drop `self._readings[entity_id] = (want, None)`: `rc=1 fails=1` (`#4412` check).
- `disinfection.py` `release` drop `log_held(self, ..., False)` before `self.lost.append(owned)`: `rc=1 fails=1` (`dr-5` check).

## Null control

Failing tests run against unmodified `origin/main` `89df4c1b29` before production edits:

- `tests/features_cycle.py`: `2 of 7 FEATURE CHECKS (CYCLE SEAM) FAILED` (`#4398` `D16-k1-1` and `D16-k3-1` left `switch.hp='off', number.freq='45', number.valve='18'`). Fresh-plan and released-entry null controls pass untouched.
- `tests/features_actuation.py`: `8 of 216 FEATURE CHECKS (ACTUATION SEAM) FAILED` (`#4400` restore/release landed while unavailable; `#4412` sent 2 `turn_off` calls with `owned=['switch.dis']`; `#4499` logged 7 warnings/errors across 6 failing attempts + recurrence, 14 for dual-topic MQTT, 14 for `DisinfectionSwitch._write`). Null controls (available entity, MQTT topic restore, unowned switch, accepting writes) pass.
- `tests/features_plan.py`: `pw-4406` boundary retry failed (`{None: (['1', '2'], [1, 2]), 'mqtt': (['1'], [1, 2]), 'entity': (['1', '2'], [1])}`). Null controls (no failure, fresh plan, healthy valve/freq step, configured curve) pass.

## Figures

- `tests/features_cycle.py` (`PYTHONPATH=tests/hastub python3 tests/features_cycle.py`): `ALL 7 FEATURE CHECKS (CYCLE SEAM) PASSED` (rc 0).
- `tests/features_actuation.py` (`PYTHONPATH=tests/hastub python3 tests/features_actuation.py`): `ALL 216 FEATURE CHECKS (ACTUATION SEAM) PASSED` (rc 0).
- `tests/features_model.py` (`PYTHONPATH=tests/hastub python3 tests/features_model.py`): `ALL 333 FEATURE CHECKS (MODEL SEAM) PASSED` (rc 0).
- `tests/features_plan.py` targeted `#4406/#4399/#4409/#4589` blocks: `ALL 11 FEATURE CHECKS (PLAN SEAM) PASSED` (rc 0); full `tests/features_plan.py` exceeded the local command timeout and is left to CI's scoped lane.
- `tests/entities.py` `R10 N-log-flood barrier` check: `total found: 72 total allowed: 72`, `keys found: 59 keys allowed: 59`, `verdict: {}` (moved `80 -> 72`, above the `>= 60` floor). `tests/entities.py` through `P6 S` passed (`no solve seed stays at its constructor default unless declared, and no declaration is stale (P6 S)`). Full `tests/entities.py` exceeded the local 10-minute sandbox limit and is left to CI.
- `tests/structure.py` (`python3 tests/structure.py --record`): zero regressions, 4 metrics improved (`class_excess_loc 16437 -> 16425`, `in_function_copies 10 -> 9`, `max_class_loc 7443 -> 7426`, `module_excess_loc 21584 -> 21565`).
- `wc -l`: `sensor.py` `3091` (was `3093`, `-2`), `pump_arbiter.py` `2407` (was `2414`, `-7`), `coordinator.py` `11108` (was `11118`, `-10`), `tests/features.py` `106226` (unchanged).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (rc 0).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD` (rc 0).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-seam-actuation-release --commits HEAD --over 89df4c1b29d87e25e92ff3b0a435cff51c461535`: clean (rc 0).
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS -0.0063 WORSENS (inadmissible: coord_footprint 2520->2531)`.
- `tests/golden/`: untouched (0 diff lines); `VERSION`, `manifest.json`, and `RELEASE_NOTES.md`: untouched (0 diff lines).

## Architecture score

`Architecture score: dS -0.0063 WORSENS (inadmissible: coord_footprint 2520->2531)`.

- `coord_footprint` 2520 -> 2531: +11 logic statements required for real new outcomes and latch clears inside `coordinator.py` and `pump_arbiter.py` that cannot be removed without dropping behaviour:
  - `#4400`: `pump_arbiter._write` branches on `not delivers_to(state)` returning `not release` (same justification as `prework/r12/4400`).
  - `#4398`: `coordinator._async_hand_back` plus `actuated` tracking and the `_async_update_data` `finally` invocation ensure read-failed cycles and mid-`_overlay_boost` raises hand back stale writes.
  - `#4409`: `coordinator._actuate_plan` captures `held.step_pending` and `_async_step_tail` captures `valve_pending` so failed frequency/valve writes retry on the 1-minute tick.
  - `#4499`: `log_held(..., False)` clears latches on recovery in `pump_arbiter._write`, `pump_arbiter.switch_supply`, and `coordinator._command_frequency` as required by `log_latch`.
  - No `*_budgets.json` metric was raised; four `tests/structure_budgets.json` metrics moved strictly down (`class_excess_loc`, `in_function_copies`, `max_class_loc`, `module_excess_loc`).

## Red checks

- `tests / mutation`: 31 added/edited candidate sites without a ledger disposition yet (listed under `## Unpinned sites` below); `mutation-autofix` pins killed sites once the PR opens (`ci-autofix.md`). All 11 stale pins from `origin/main` were deleted in `5dc17b4524`.

## Unpinned sites

31 sites added/edited by this diff (each pinned by `mutation-autofix` once the PR opens, or triaged if any survives; targeted proofs are in `## Mutation proof`):

- `custom_components/heatpump_optimizer/coordinator.py:3558 BOOLOP` (pin on PR open)
- `custom_components/heatpump_optimizer/coordinator.py:3559 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/coordinator.py:6063 GUARD_OFF` (proof above; pin on PR open)
- `custom_components/heatpump_optimizer/coordinator.py:6752 BOOLOP` (hand-killed above; pin on PR open)
- `custom_components/heatpump_optimizer/coordinator.py:6752 GUARD_OFF` (pin on PR open)
- `custom_components/heatpump_optimizer/coordinator.py:7568 RETURN_DEL` (hand-killed above; pin on PR open)
- `custom_components/heatpump_optimizer/coordinator.py:7579 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/coordinator.py:7600 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/coordinator.py:10597 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/disinfection.py:204 GUARD_OFF` (proof above; pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:194 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:344 BOOLOP` (hand-killed above; pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:345 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:391 CMP_BOUND` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:391 GUARD_OFF` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:392 CMP_BOUND` (proof above; pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:427 CMP_BOUND` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:430 GUARD_OFF` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:606 BOOLOP` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:610 BOOLOP` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:610 CMP_BOUND` (hand-killed above; pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:610 GUARD_OFF` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:620 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:627 GUARD_OFF` (pin on PR open)
- `custom_components/heatpump_optimizer/heat_curve.py:631 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/off_restore.py:341 RETURN_DEL` (pin on PR open)
- `custom_components/heatpump_optimizer/off_restore.py:356 BOOLOP` (pin on PR open)
- `custom_components/heatpump_optimizer/off_restore.py:356 GUARD_OFF` (proof above; pin on PR open)
- `custom_components/heatpump_optimizer/pump_arbiter.py:1631 BOOLOP` (pin on PR open)
- `custom_components/heatpump_optimizer/pump_arbiter.py:1631 GUARD_OFF` (pin on PR open)
- `custom_components/heatpump_optimizer/pump_arbiter.py:1633 GUARD_OFF` (proof above; pin on PR open)

## Forward-carry

n/a: design carries (`dr-2`, `dr-3`, `dr-6`, `dr-7`, `dr-9`, `dr-11`) are already recorded in approved `design/r12-seam-actuation-release-r2` (`b756ba1997`) and summarized under Notes retained from design `r2` above; this diff introduces no new downstream carry.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
