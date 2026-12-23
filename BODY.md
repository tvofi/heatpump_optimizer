Closes #4430. Closes #4438. Closes #4727. Closes #4718. Closes #4686. Closes #4452.

Away, holiday, comfort and manual modes each own one floor or one rule (R12-SEAM-modes, ADR-R12-007).

- **#4430** `away.solve_bands` applied the 15 C economy clamp to the solve-wide minimum: it raised an away floor already under 15 C, and the later 0.5 K night offset took a widened floor to 14.5 C. The widening now only lowers a floor, and `get_temp_bounds` stops a widened night floor at 15 C. A floor already lower for another reason (away, holiday) is kept.
- **#4438** The away recovery was sized to the weekday comfort at the current hour. `away.comfort_lookup` gives the comfort in force at the return instant (weekend, holiday, day or night), for the calendar return and for the manual away switch.
- **#4727** and **#4718** pin the recovery estimate's stop at the target and the holiday setback at exactly `day_start` and `day_end`. No production change.
- **#4686** `comfort_band` judges the everyday, weekend and holiday pairs through one `_pair_violations`.
- **#4452** `apply_manual_plan` pins act in comfort and boost, and `off` reports no active override. `ManualOverride.judge_now` records step 0's safety releases where a solve records its own. While space is pinned off, a tank under its minimum, or a hot-water slot pinned on, still runs as hot water only. A hot-water pin-off reaches the pump's duty in comfort too. A combi store is judged against the temperature that delivers the tap minimum, as the solve judges it; `_guard_floor_hold`, the power guard's twin of that comparison, had the same raw reading and is corrected with it. A hot-water-only step publishes its charge as the solve's own does, comfort keeps its own flow hold while hot water is pinned off, and the hot-water lease does not hand a held space pin back to the baseline.

Limit, stated in the README and the configuration guide: comfort and boost read a pin at each optimization cycle. The one-minute step tick re-cuts only a plan's steps, and widening it belongs to the cycle's own group (R12-SEAM-cycle).

Alternative refused for #4452: publishing the override as suspended in comfort and boost. It makes the sensor true and leaves the service doing nothing there. Alternative refused for #4430: clamping per caller, which leaves the night offset outside the rule.

Behaviour per setup (a cell where it differs; the #4452 cells are the test's own rows, run in comfort and in boost):

| setup | #4430, #4438 | #4452, space pinned off |
|---|---|---|
| no hot water | same as every setup | pump off; hot-water pins and a stale tank reading are ignored |
| one zone | floor judged on the room | released when the room is under the floor; the upper floor's reading is ignored |
| several zones | one floor for the solve | released when the room or either floor zone is under the floor |
| combi tank | same | hot water only while the tank is under its minimum; the minimum is converted into the store's own temperature, as the solve does |
| separate tanks | same | the hot-water tank's reading decides; the buffer is not read |
| hybrid | same | the same action; the second source's rule does not read it |

No legionella cycle is planned in comfort or boost, before or after this change, so no pin can hold one back there.

## Head

`2d03a9dcd067b30ae218dd4da63fd6f85d3606d5`, with `origin/main` at `7aaeca63f471` merged (2026-12-23 02:50 UTC).

## Mutation proof

Failing first: the new `tests/manual_plan.py` cells against the previous handoff's production code read `2 of 168 manual plan checks FAILED` (8 of 10 comfort cells and 4 of 10 boost cells wrong).

- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1383 LINE_REVERT: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1489 LINE_REVERT: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:914 LINE_REVERT: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/away.py:577 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/away.py:581 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/away.py:610 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/away.py:437 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:3085 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:8592 LINE_REVERT: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit`

By `python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant "<site>" --cmd "<check>"`. The sites whose lines this diff leaves alone, mutated by hand:

- #4718, `holiday_setback`: `start < hour < end` and `start <= hour <= end` each redden `4718 holiday setback day_start and day_end boundaries` in `tests/guard_pins.py` (1 of 615).
- #4727, `estimate_recovery_hours`: `if False:` for the target test reddens the target check in `tests/features_model.py` (24.0 h against 1.0 h).
- #4430, `get_temp_bounds`: `if False:` for the widened night floor reddens both #4430 checks in `tests/features_model.py` (42 of 96 cases).
- #4452, the combi minimum: the raw reading in place of the store-frame one reddens the combi cell in comfort and in boost, and in `_guard_floor_hold` the power guard's check.

## Null control

Each finding's harness, run unmodified from its finder ref at `origin/main` and at the head:

| issue | harness (sha1) | reading | `origin/main` | head | null |
|---|---|---|---|---|---|
| #4430 | `away_economy_floor.py` (8dd8d89e) | economy minus auto mean room, away 10 C | +3.668 K | +0.000 K | away 18 C: -0.230 K at both |
| #4430 | same | economy planned heat, away 10 C | 50.620 kWh | 16.355 kWh | auto: 16.355 kWh at both |
| #4430 | `c_economy_floor.py` (cbcb3922) | economy night minimum, configured 16 C | 14.473 C | 14.996 C | auto: 15.486 C at both |
| #4438 | `away_recovery_target.py` (3acc8ff9) | shortfall at a Saturday return | 1.462 K | 0.396 K | weekday return: 0.069 K at main, -0.074 K at head |
| #4438 | same | recovery starts before the return | 9.25 h | 16.00 h | weekday: 9.25 h at main, 11.25 h at head |
| #4452 | `svcA_manual_fixed_mode.py` (f28ae770) | pinned off, running, unreported, comfort / boost | 1 / 1 | 0 / 0 | auto: 0 at both |
| #4686 | `m7_comfort_band_diff.py` (178e5a49), base set to `origin/main` | findings differing over 40000 option sets | - | 0 | holiday pair floored: 20328 |
| #4727 | `probe.py away293` (727ed58f) | estimate, clean / mutant | 1.0 / 24.0 h | 1.0 / 24.0 h | flat by design: the fix is a check |

The harnesses live on the finders' refs, not in this tree.

## Figures

- `python3 tests/manual_plan.py`: `ALL 171 manual plan checks PASSED`; the two fixed-mode checks hold 14 cells each.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `class_excess_loc` 16375 to 16369, `max_class_loc` 7428 to 7422, `module_excess_loc` 21519 to 21515, no metric up.
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD`: `Architecture score: dS +0.1699 IMPROVES` (`params_over_10` 8 to 7).
- `python3 tests/env_drift.py --all origin/main`: `NO UNCLAIMED DRIFT: 57 scenario(s)`, so installs using none of these settings keep their goldens; no fixture is claimed.
- `python3 tests/closure.py select --diff origin/main`: `MODE: SCOPED -- 39 script(s) run`.
- `python3 tests/features_model.py`: `ALL 336 FEATURE CHECKS (MODEL SEAM) PASSED`; the away checks sit there because `tests/features.py` is frozen.
- `python3 tests/entities.py`: `ALL 3254 ENTITY CHECKS PASSED`.
- `python3 tests/features.py`: `ALL 6488 FEATURE CHECKS PASSED`.
- `python3 tests/stress.py`: one check of 133 red, "its report costs less than one reference solve" (161.1 ms against 66.6 ms); the same check is red at `origin/main` on the same host (66.1 ms against 29.5 ms). The solver-work and solve-cost checks against `origin/main` pass.
- `tools/pr/prepr.sh` (scoped, code steps skipped): `PRE-PR: 2d03a9dcd067b30ae218dd4da63fd6f85d3606d5 0000000000000000000 rc=0`.

## Unpinned sites

Every other mutant that `mutant_run.py --list` draws on the production files is killed by `tests/manual_plan.py`, `tests/features_model.py`, `tests/guard_pins.py` or `tests/config_flow_steps.py`. Two change nothing observable:

- `away.py:556 CONST_SWAP` (minutes over 120): equivalent, the day window's edges are whole hours.
- `comfort_band.py:31 LINE_REVERT`: equivalent, it restores an unused import.

Each added site, killed by the script named and left to `mutation-autofix` to pin:

- `custom_components/heatpump_optimizer/away.py:437 GUARD_OFF`: killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/away.py:439 CLAMP_DROP*2`: killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/away.py:556 RETURN_DEL`: killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/away.py:558 RETURN_DEL`: killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/comfort_band.py:154 CMP_BOUND`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:154 GUARD_OFF`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:166 CMP_BOUND`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:166 GUARD_OFF`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:187 BOOLOP`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:187 CMP_BOUND*2`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:187 GUARD_OFF`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:197 CMP_BOUND*2`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:198 CMP_BOUND`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:198 GUARD_OFF`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:208 RETURN_DEL`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/comfort_band.py:267 GUARD_OFF`: killed by `tests/config_flow_steps.py`
- `custom_components/heatpump_optimizer/coordinator.py:4196 BOOLOP`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/coordinator.py:4196 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/coordinator.py:4201 CMP_BOUND`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/coordinator.py:8327 RETURN_DEL`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/coordinator.py:8592 BOOLOP`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/coordinator.py:8592 CMP_BOUND`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/coordinator.py:8592 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:274 BOOLOP`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:274 CMP_BOUND`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:275 BOOLOP`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:287 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:419 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:425 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:429 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:431 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:433 RETURN_DEL`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:439 RETURN_DEL`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:449 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:451 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/manual_plan.py:453 RETURN_DEL`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/optimizer.py:3083 CMP_BOUND*2`: killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:3085 BOOLOP`: killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:3085 GUARD_OFF`: killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:3086 CLAMP_DROP*2`: killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:839 BOOLOP`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:839 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:914 BOOLOP`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:914 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1383 GUARD_OFF`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1489 BOOLOP`: killed by `tests/manual_plan.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1489 RETURN_DEL`: killed by `tests/manual_plan.py`

## Red checks

`mutation` (`tests / mutation`): the diff adds sites the ledger does not yet pin; `mutation-autofix` records them. The cheaper detector already exists and ran before the handoff: `ci_predict.py` lists every one, and each is dispositioned above. Its standing cost is the scoped `prepr.sh` step, so no further detector is owed.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
