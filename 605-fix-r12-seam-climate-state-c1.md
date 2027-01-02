Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `fix-r12-seam-climate-state-c1`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

**Sibling sweep before you return**: for each defect you fix, run the issue's class rule or a grep that returns every place of the same shape, and give each one a disposition in the body with the command. Two of tonight's six blocked reviews were a fixed defect with an unfixed sibling.

# Fixer brief: R12-SEAM-climate-state

Role: `dev/governance/roles/fixer.md`. Size M, severity high, architecture decision ADR-R12-011. This file is the whole scope: build the five findings below and nothing else. It replaces the roster's text for this group.

`W/` means `custom_components/heatpump_optimizer/`. Every reading below was taken on main `d61fb33c08`. Take each one again at your merge base, with your own harness. No issue is filed for any of the five, so the body closes none.

## Order

- The group has no `after` edge, so nothing has to merge first. It can start now.
- Other round-12 branches edit the same files. `learners-admission`, `structure-counters-r2` and `actuation-release` touch `W/climate.py`; `learners-admission` also touches `W/boost.py`. `plant-laws`, `services-repairs` and `structure-counters-r2` touch `W/entity.py`. `entity-metadata` and several others touch the translations. Expect a merge, not a wait.

## Shape

The climate entity shows what the pump is delivering now. It takes that from one derived view of the published action and payload, not from separate copies that can disagree. Put a rule that two entities need in one helper in `W/entity.py` or in the payload, not in each entity.

**Do not fix the first finding by clearing `heat_pump_on` in `W/boost.py: _zero_blocked`.** Its docstring gives the reason: `_apply_action` commands the supply switch from that flag, so clearing it for a single-channel block would switch the supply off. Change what is shown, not what is commanded.

## D8-s1-02 (high): a blocked pump still reads as heating

- **Claim:** when a block stops the only running channel, the climate entity says it is heating at 0.0 kW, and its `optimizer_mode` keeps the mode from before the block. A space block with hot water still running also keeps the old mode.
- **Seam:** `W/climate.py: hvac_action, extra_state_attributes`; `W/entity.py: action_heating, action_heating_channels`; `W/boost.py: _zero_blocked`.
- **Metric:** blocked cases where the action is heating and `recommended_power_kw` is 0.0. Reading: 2. Blocked space cases with an old `optimizer_mode`. Reading: 2.
- **Perturbation:** derive action and mode from the remaining draws, in memory. Both read 0.
- **Shape:** with a block in force and both draws zero, the action is idle and the mode is `idle`. With space blocked and hot water drawing, the mode is `hot_water`. The plan views' `active_now` uses the same rule through `action_heating_channels`; keep the two in step.
- **Failing test first:** adopt a hot-water-only step (0.0 kW space, 1.6 kW hot water, pump on), block hot water, publish, and assert idle. Then a space-only step with space blocked, and a step with both channels and space blocked.
- **Null controls:** the same steps without a block keep today's action and mode; the supply-switch command is the same before and after the fix in every case; a full block still commands the switch off.
- **Combination matrix:** space only, hot water only, both; block on space, hot water, both, none; supply switch, MQTT heat curve and frequency control as the actuator; one and two zones.

## D8-s1-03 (medium): a hot-water boost before the first plan

- **Claim:** before the first solve, a hot-water boost runs, and the climate entity says `dhw_heating_active` is false.
- **Seam:** `W/coordinator.py: _apply_unsolved_payload`, which always writes false; the solved path reads the action.
- **Metric:** unsolved boost cases where the action's flag is true and the entity's is not. Reading: 1.
- **Perturbation:** keep the action's own flag when there is no plan. Reads 0.
- **Shape:** the unsolved payload takes the flag from the current action, as the solved one does. The key set of the payload does not change.
- **Failing test first:** no result, an idle action, a hot-water boost, publish, and assert the attribute is true.
- **Null controls:** no boost and no plan stays false; a space boost stays false; the solved payload is unchanged.
- **Combination matrix:** boost on hot water, space, both, none; with and without a plan; hot water configured and not.

## D8-s1-05 (low): the heat-curve displacement is missing before a plan

- **Claim:** when the action has no displacement, the coordinator publishes the one in force and the climate entity shows nothing.
- **Seam:** `W/climate.py: extra_state_attributes`; `W/coordinator.py: _ecl110_view`.
- **Metric:** cases where the payload's `ecl110_displace` has a value and the entity's differs. Reading: 1 (3.5 against nothing).
- **Perturbation:** read the payload's value. Reads 0.
- **Shape:** the entity reads `ecl110_displace` from the payload, which already has the fallback.
- **Failing test first:** no result, a displacement of 3.5 in force, an action without one, publish, and compare.
- **Null controls:** an action with a displacement shows the same value as today, zero included; without a heat-curve output the attribute stays empty.
- **Combination matrix:** action with and without a value; value zero, positive, negative; heat-curve output configured and not.

## D8-s1-06 (low): a hot-water set-point without hot water

- **Claim:** houses without hot water show a hot-water set-point of 55.0, which is only the default.
- **Seam:** `W/climate.py: extra_state_attributes`; `W/coordinator.py: _dhw_view`.
- **Metric:** configurations with hot water off that show a set-point. Reading: 7 of 7.
- **Perturbation:** publish nothing when hot water is off. Reads 0.
- **Shape:** the attribute stays and its value is empty when `dhw_enabled` is false. `W/sensor.py` publishes the same key in two places: check them and apply the same rule. Keep the key, because templates read it.
- **Failing test first:** a minimal configuration without hot water; assert the attribute is there and empty.
- **Null controls:** with hot water on, the configured set-point is unchanged; solver input is unchanged and golden fixtures do not move.
- **Combination matrix:** hot water on and off; one and two zones; with and without a mixing valve; with and without a tank sensor.

## D8-s2-01 (medium): the translated name is never shown

- **Claim:** the climate entity has a translated name, but `_attr_name = None` hides it. Sorted by name, the heat entities split into two runs in five languages.
- **Seam:** `W/climate.py: HeatPumpOptimizerClimate`; `W/entity.py` (`_attr_has_entity_name`).
- **Metric:** of six languages, those where the `heat` family is split when sorted by entity name. Reading: 5 (da, de, fi, nb, sv).
- **Perturbation:** remove `_attr_name = None`, in memory. Reads 0.
- **Shape:** the shown name follows the language. Check one thing before choosing how: with `has_entity_name`, Home Assistant normally shows the device name followed by the entity name, so removing the line may show "Heat Pump Optimizer Heat Pump Optimizer" in English. This has not been measured. If it does, translate the device name instead, or bring the choice back in your report. Entity ids do not change.
- **Failing test first:** build the entities, compute the name Home Assistant would show, and assert one `heat` run per language. The present checks read only the catalogues and cannot see this.
- **Null controls:** English shows no repeated name; every `entity_id` is the same before and after; no other family splits.
- **Combination matrix:** six languages; new and existing installation; sorted by entity name and by full name.

## Finish

- Tests go in `tests/features_surface.py` unless a closer owner exists. A test calls the real publish path; it does not repeat the formula.
- The body gives each finding its reading at the merge base and at the head, its null controls and its mutation proof.
- An item you do not build is named in the body as open, with the reason.
- Keep the climate entity's unique id and entity id exactly as they are.
- Mutation proof and pins for every site you add or edit (`--pin-killed` on your own head), the scoped gate, `tests/structure.py` and
  `tests/entities.py` green without raising a budget; if only a raise would do, stop and say so in your comms log.
- Start from origin/main on a new branch. Push to `refs/heads/handoff/r12-seam-climate-state` with the body in `BODY.md` on your comms ref,
  following `.github/PULL_REQUEST_TEMPLATE.md`, then write DONE with the head. Refs only, never a pull request. Few GitHub REST calls.


Comms topic `fix-r12-seam-climate-state-c1`