R11-OWNER-COMFORT-HOLIDAY-BAND (owner report, live install, 2026-12-17). Options -> Comfort, minimum 18 -> 19.5 over a stored holiday pair night 18 / day 19.5 returned `{'holiday_comfort_temp_night': 'comfort_outside_band'}`. That error was keyed to a field inside the collapsed `holiday` section, so the save failed with no visible message.

Three causes, three repairs:

1. `comfort_band._pair_violations` bounded the holiday pair from below by the everyday `min_temperature`. A holiday is a deliberate setback, so `violations()` now calls the holiday pair with `floored=False`.
   Rule per pair, at the head:
   - weekday: `min <= day <= max`, `night <= day`, `min <= night` while `min <= COMFORT_TEMP_NIGHT_SELECTOR_MAX`, `night <= max`, `start < end`. Unchanged.
   - weekend (`*_weekend`): the same rules, floored by `min_temperature`. Unchanged, because a weekend is everyday comfort.
   - holiday (`holiday_comfort_temp_*`): `day <= max`, `night <= max`, `night <= day`, `start < end`, plus its own selector limits. The everyday minimum no longer bounds it from below.
   - away (`away_temperature`): never a `comfort_band` input. Its own selector bounds it to 5-21 °C. It stays unchanged, and a test now pins that it saves below the minimum.
2. The solve now delivers that setback (owner decision: repair (a), honour the setback). `OptimizationConfig.get_temp_bounds` lowers the floor on a holiday date to the saved holiday target for that hour when the target is below the everyday floor: `min(floor, holiday_comfort_day)` in the holiday day window, `min(floor, holiday_comfort_night)` outside it. The floor is not lowered when the date is not a holiday, the holiday value is unset, or the value is at or above the floor. `raised_floor` takes that `low` unchanged, so the model margin and room lift ride on the setback and the mold floor stays a `max` above it. `slot_drivers.away_floor_drops` reads `get_temp_bounds` at both ends, so the why-now holiday drop now names the 1.0 K the setback takes off. The curve learner's comfort tracker (`_track_curve_comfort`) read the floor without the instant, so every delivered holiday night would have scored as a comfort miss and reset the learned bias. It now passes `when=now`.
3. Any form error keyed to a field inside a `section()` was invisible. Home Assistant's `ha-form` renders an error only beside the top-level item that error names: `getError = (obj, item) => obj[item.name]`, and `ha-form-expandable` passes no `error` to its inner `ha-form` (home-assistant/frontend `dev`, `src/components/ha-form/ha-form.ts` blob `b902f1de95fffa6f33194bb56665e3eebea03c5e`, and `ha-form-expandable.ts`). So the problem was never only the collapse: an error in the first, expanded `band` section was invisible too. The new `config_flow._surface_section_errors`, called from the one `_StoredValuesAlwaysFit.async_show_form` wrapper every form passes through, expands each section that holds a refused field. It also keys that field's first code by the section's name, beside the field's own key. This also covers the stored-value-widening errors that wrapper adds. Unchanged at this head.

Alternatives for repair 2: (b), keeping the holiday pair floored and shipping part 3 alone, was the owner's other option and lost to the owner decision. Lowering the floor to the `_comfort_pair` night value with no holiday-value check lost too. It would also lower the floor on a holiday date with no holiday pair configured, wherever the everyday night sits below the minimum, so the null control would not hold.

## Head

`cc059ebd50a0c3404ec2d6a815ea59a9e85e3755` (on `63754ed78fd4aef2f82b02b2eb71b7d9773dc002`, the bot's `ci: pin killed mutants`, kept) repairs the one red `ciproxy/4339-bac749c5` read, `tests/config_flow_steps.py` `FAIL active room source with neither probe nor flag returns room_source_needs_input [{'room_source_a_kind': 'room_source_needs_input', 'room_source': 'room_source_needs_input'}]`. The PR causes it, as a semantic merge conflict. At merge base `88f91c73b8` the script reads `ALL 1021 checks PASSED`, and at `63754ed78f` it reads `1 of 1032 checks FAILED`. Main's #4244 check `options_room_source_steps` asserts the pre-#4339 error dict exactly. `_surface_section_errors` keys a refused field's code by its holding section too, and `room_source_a_kind` sits in `group="room_source"` (`config_flow.py` `_room_source_fields`). Keeping the code off the section would hide that refusal in a collapsed section, the defect this PR fixes. So the production seam stays as it is, and the check moves to the contract, like its two siblings this PR already moved (`band`, `credentials`). It now also asserts that the `room_source` section renders `collapsed=False`. Production is unchanged in this delta.

`bac749c5ff6f4aa7f6d8b41a3c451fda6ab18ddf` merges the authored code head `f2277842d5e86439061ccf4c7866de9dce4ee8be`.

`c861b735c7cce4010074fdaa073a5f1f65632ab4` merges the authored code head `f2277842d5e86439061ccf4c7866de9dce4ee8be`.

`c861b735c7cce4010074fdaa073a5f1f65632ab4` re-keys 7 `## Unpinned sites` line(s) the main merge moved from `f2277842d5e86439061ccf4c7866de9dce4ee8be`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/optimizer.py:3059 BOOLOP -> custom_components/heatpump_optimizer/optimizer.py:3062 BOOLOP; custom_components/heatpump_optimizer/optimizer.py:3059 CMP_BOUND -> custom_components/heatpump_optimizer/optimizer.py:3062 CMP_BOUND; custom_components/heatpump_optimizer/optimizer.py:3059 GUARD_OFF -> custom_components/heatpump_optimizer/optimizer.py:3062 GUARD_OFF; custom_components/heatpump_optimizer/optimizer.py:3083 CMP_BOUND -> custom_components/heatpump_optimizer/optimizer.py:3086 CMP_BOUND; custom_components/heatpump_optimizer/optimizer.py:3086 GUARD_OFF -> custom_components/heatpump_optimizer/optimizer.py:3089 GUARD_OFF; custom_components/heatpump_optimizer/optimizer.py:3087 CLAMP_DROP -> custom_components/heatpump_optimizer/optimizer.py:3090 CLAMP_DROP; custom_components/heatpump_optimizer/optimizer.py:3088 RETURN_DEL -> custom_components/heatpump_optimizer/optimizer.py:3091 RETURN_DEL.

`f2277842d5e86439061ccf4c7866de9dce4ee8be` (code head, `handoff/r11-holiday-band-4339-r2`), on the reviewed head `c9abe0422351510b88908cf83d506103f072b440`. No merge of `origin/main`: `git merge-tree --write-tree origin/main HEAD` exits 0 (`88962284d8`, `2026-12-18T13:33Z`).

Repairs at this head, answering the block `fix-incomplete` at `c9abe04223` (`probe/rev-4339-ea1d9b53`):
- `optimizer.py`: `get_temp_bounds` honours the holiday setback (repair 2 above).
- `optimizer.py`: `_comfort_pair`'s holiday and weekend branches each overrode the same four fields with four `if`s. They are now one override tuple per profile, with the same precedence: holiday over weekend, and an unset field keeps its everyday value. This is the payment for `module_excess_loc`, see Architecture score.
- `coordinator.py`: `_track_curve_comfort` reads `get_temp_bounds(hour, when=now)`.
- `slot_drivers.py`: the `away_floor_drops` docstring states the lowered floor.
- `tests/entities.py`: the D12 solve rows, the attribution check, the curve-tracker floor check, and the clamp check (a holiday target above the floor leaves it).
- `tests/mutation_ledger/killed_by/optimizer.py/`: 16 rows dropped whose old pin lines the refold and the `get_temp_bounds` rewrite removed. `mutation_table.py --pin-killed` refused each with `disposition names no site the inventory generates`.
- `tests/structure_budgets.json`: `module_excess_loc` re-recorded down.

## Mutation proof

The repair's two new sites are mutated by hand: the floor branch is an added line, so `mutant_run.py --list` draws no `LINE_REVERT` on it, only its `GUARD_OFF`. Each hand mutant is applied in its own worktree at this head, and `PYTHONPATH=tests/hastub python3 tests/entities.py` (`ALL 3222 ENTITY CHECKS PASSED` unmutated) is run on it:

- `custom_components/heatpump_optimizer/optimizer.py:3086 GUARD_OFF` (`if setback is not None and when is not None and when.date() in self.holiday_dates:` -> `if False:`, the `c9abe042` floor): killed by tests/entities.py, `3 of 3221 ENTITY CHECKS FAILED`. The three are `FAIL a holiday night is planned down to the saved 18 C setback ... [{'one zone': 19.0, 'two zones': 19.0, 'mold floor 18.6': 19.0, ...`, `FAIL away_floor_drops reads a holiday setback below the floor ... [[0. 0.]]` and `FAIL the curve learner's comfort floor is 18 at a holiday night hour and 19.0 on a working night ... [[19.0, 19.0]]`.
- `custom_components/heatpump_optimizer/coordinator.py:8997 LINE_REVERT` (`get_temp_bounds(hour, when=now)` -> `get_temp_bounds(hour)`): killed by tests/entities.py, `1 of 3221 ENTITY CHECKS FAILED`, the tracker row alone: `FAIL the curve learner's comfort floor is 18 at a holiday night hour and 19.0 on a working night ... [[19.0, 19.0]]`.

`mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<m>' --cmd 'python3 tests/config_flow_steps.py'` (`PYTHONPATH=tests/hastub`) for part 1 and part 3's line reverts at this head:

    PROOF custom_components/heatpump_optimizer/comfort_band.py:194 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:3031 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:3714 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit

`--probe` with `--cmd 'env PYTHONPATH=tests/hastub python3 tests/entities.py'` read `VACUOUS ... rule B: the killing check fails on the unmutated head` for both new sites. That held under the default `--copy-tree`, where a `git archive` copy has no `.git` and `tests/entities.py` shells out to `git`. It held under `--in-place` too, while the same script passes when run directly at the same head. Hence the hand mutation above.

The fix reverted against the new rows (production `optimizer.py` restored to `c9abe042`, the head's `tests/entities.py` block exec'd by a scratch driver): `FAIL a holiday night is planned down to the saved 18 C setback ... | {'one zone': 19.0, 'two zones': 19.0, 'mold floor 18.6': 19.0, 'room lift 0.5': 19.5, 'no holiday (null control)': 19.37}` and `FAIL away_floor_drops reads a holiday setback ... | [0. 0.]`. At the head both pass, with `{'one zone': 18.09, 'two zones': 18.0, 'mold floor 18.6': 18.6, 'room lift 0.5': 18.5, 'no holiday (null control)': 19.37}` and `[1. 0.]`.

The part-1 and part-3 file-by-file reverts recorded at the previous head stand: this head changes neither `comfort_band.py` nor `config_flow.py`, and the reviewer re-ran their mutants at `c9abe042` (`ev/mutants.txt`, 4 of 1007 checks failing per mutant).

## Null control

- A working day keeps the everyday floor and its plan is unchanged. The solve row "no holiday (null control)" reads 19.37 at both `c9abe042` and this head. The harness's working-day 03:00 reads `temp_bounds=(19.0, 23.0)` at both ends.
- An install with no holiday keys never reaches the new branch: `setback is not None` guards it, and `holiday_dates` is empty without a holiday calendar. Goldens: `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub python3 tests/golden.py` at this head printed `NO UNCLAIMED DRIFT: 57 scenario(s) checked against 2f8bf998816f4b9902052054afa004facd88423a` and `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`. Neither claim file is touched (three-dot diff).
- A holiday pair at or above the floor keeps the floor: `min(floor, setback)` returns the floor. The holiday 12:00 harness row reads `(19.5, 23.0)` at both ends.
- `_comfort_pair`'s refold is behaviour-neutral. Every weekend and holiday check passes at this head: `tests/features.py`, `tests/features_plan.py`, `tests/entities.py` and `tests/guard_pins.py` (Figures). That covers R10-WHY-NOW-WIDGET's holiday-day-start row and the room-lift holiday rows.
- Part 1 and part 3 null controls as before: `options_comfort_holiday_setback` "null control: with no holiday configured the same raise saves and stores no holiday key", and "an in-range page keeps its own schema object".

## D12 matrix

Part 1 and part 3 are entry-wide (the 8-row entry-point table at the previous head, unchanged). The floor change reaches the solve on these D12 axes, each a row of the `tests/entities.py` check "a holiday night is planned down to the saved 18 C setback under a 19.5 minimum, one zone and two; ...". The rows are read over the second holiday night (26 December, 02:00-06:00) of a 48 h solve from 24 December 12:00. The house is a fast one (`room_thermal_mass` 2, `heat_loss_coefficient` 0.3, outdoor -5 °C) that can cool to the setback overnight; the default house cools about 0.1 K/h and never reaches it within one night, so it cannot discriminate.

| row | min planned temp, c9abe042 | head | accepted band |
|---|---|---|---|
| one zone | 19.0 | 18.09 | 18.0-18.2 |
| two zones (coldest of upper/lower) | 19.0 | 18.0 | 18.0-18.2 |
| mold floor 18.6 (`min_temp_floors`) | 19.0 | 18.6 | 18.55-18.7 (the mold floor holds above the setback) |
| room lift 0.5 K (`min_temp_margins`) | 19.5 | 18.5 | 18.45-18.7 (the lift rides on the setback) |
| no holiday date (null control) | 19.37 | 19.37 | 19.0-19.5 |

Two other rows close the floor's readers: "away_floor_drops reads a holiday setback below the floor as 1.0 K at night and 0 by day, and None with no holiday date", and "the curve learner's comfort floor is 18 at a holiday night hour and 19.0 on a working night".

Unreached: buffer, secondary heat, mixing valve, DHW, emitters and cooling. The floor is a per-step array the solve shares across them, and none reads `holiday_*` or `get_temp_bounds`. Optional sensors: the curve tracker's room-unread gate is upstream of the floor read and unchanged.

## Figures

Repair delta at `cc059ebd50a0c3404ec2d6a815ea59a9e85e3755`, `origin/main` `88f91c73b8`, `2026-12-18T16:47Z`, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`:
- merge base `88f91c73b8`: `ALL 1021 checks PASSED`; `63754ed78f`: `1 of 1032 checks FAILED` (the room-source row); `cc059ebd50a0c3404ec2d6a815ea59a9e85e3755`: `ALL 1032 checks PASSED`, `step_opt_building happy=69/69 error_branches=12/12`.
- Null control: `_surface_section_errors`'s return replaced by `return (schema, errors)` at `cc059ebd50a0c3404ec2d6a815ea59a9e85e3755` reads `5 of 1032 checks FAILED`. The five are this PR's two holiday-section rows, `an inverted comfort band ...`, `clearing the stored price entity ...` and the repaired room-source row, `[{'room_source_a_kind': 'room_source_needs_input'}]`. So the edited check fails without the lift, and the other four section rows fail with it.
- Class enumeration: every exact-equality error assertion on a sectioned field is driven by the same script, which runs them all. With the lift reverted, the set that fails is exactly the five above, and all five pass at the head.
- Re-taken line-revert proofs at `cc059ebd50` (`mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD`), printed in Mutation proof under their current lines. `coordinator.py:8997 LINE_REVERT` (the line `9003` before the main merge, identical text) reads `VACUOUS rule B` under `--probe`'s archive copy (Friction), so it was mutated by hand in a worktree at `cc059ebd50`. `PYTHONPATH=tests/hastub python3 tests/entities.py` read `1 of 3227 ENTITY CHECKS FAILED`, the tracker row `FAIL the curve learner's comfort floor is 18 at a holiday night hour and 19.0 on a working night ... [[19.0, 19.0]]`.

Earlier figures, at `f2277842d5`:

Measured at `f2277842d5e86439061ccf4c7866de9dce4ee8be`, `origin/main` `88962284d8`, `2026-12-18T13:33Z`.

- Finder's harness, re-run at both ends (`ev/holiday_floor.txt`'s companion, `$SCRATCH/holiday_floor.py` sha1 `470bfb83a9ad1ef9f5a4a125f1030ccbf4cf3ade`, run from each checkout root with `python3 holiday_floor.py`):
  - `c9abe042`: `band violations: []`; holiday 03:00 `comfort_target=18.0 temp_bounds=(19.0, 23.0)`; holiday 12:00 `comfort_target=19.5 temp_bounds=(19.5, 23.0)`; working 03:00 `comfort_target=19.5 temp_bounds=(19.0, 23.0)`.
  - head: `band violations: []`; holiday 03:00 `comfort_target=18.0 temp_bounds=(18.0, 23.0)`; holiday 12:00 `(19.5, 23.0)`; working 03:00 `(19.0, 23.0)`.
  - The defect the block names (target 1 °C below the floor) reads at the base and not at the head; the null-control row is flat.
- Floor readers, enumerated by `grep -rn "get_temp_bounds(" custom_components/`, 5 call sites, each dispositioned:
  - `optimizer.py` `_build_comfort_bounds`: passes `when`, closed by this diff, pinned by the solve rows.
  - `rooms.py` `_comfort_at`: passes `when`, so it inherits the lowered floor. Its holiday steps take no lift ("a holiday date later in the horizon takes no lift at its own steps", `tests/features.py`, passes).
  - `slot_drivers.py` `away_floor_drops`, two calls: `when` at both, pinned by the attribution row.
  - `coordinator.py` `_track_curve_comfort`: closed by this diff (`when=now`), pinned by the tracker row.
- Runtime readers of the everyday `min_temp` that bypass `get_temp_bounds`, by `grep -rnE "\.min_temp\b|min_temperature\b|CONF_MIN_TEMP\b" custom_components/heatpump_optimizer/*.py`, less `const.py` and `config_flow.py`, classified by reading each site:
  - `coordinator.py` `space_pump_should_run(floor_temp=...)` (circulation) and `_guard_floor_hold` (peak guard) read `min_temp` as a hard guard. They read it the same way during every away setback. On a holiday night below the minimum they keep the circulation pump on and refuse peak-guard suppression: they err toward heat and never hold the house below the setback. Changing them to `get_temp_bounds(hour, when=now)` would also lower their floor to `min_temp - 0.5` on every ordinary night, which breaks the null control. Carry: dismissed: pre-existing for the away setback, no comfort loss, and a separate product decision on what a hard guard holds to
  - `battery.py`'s `comfort_min` (thermal-battery charge), `coordinator.py`'s ECL110 setpoint and `optimizer.py`'s setpoint mapping read `min_temp` as the bottom of a display or actuation span, not as a floor the house is held to.
  - `away.py:368` is the away shortfall against the configured floor. The remaining hits are config plumbing, schema or diagnostics.
- `python3 tests/structure.py`: `module_excess_loc` 21592 -> 21587 recorded (`gain module_excess_loc 21585 (budget 21592, -7)` before the comment split). The rule is each module's lines beyond `MODULE_LOC_LIMIT`, summed. Every other row is at or under budget.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL`.
- Comment ratchet: `PYTHONPATH=tests:tests/hastub python3 -c 'import comment_ratchet; ...gate("origin/main")'` printed `True ... no tests/ or production comment or docstring gains a sentence over 40 words`, `long_units_base=2257 long_units_head=2256`. Its null control is the commit before `845a6d1ec0`, which read `REFUSE ... slot_drivers.py: long units 0 -> 1` and `REFUSE tests/entities.py: long units 405 -> 406`.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` printed `MODE: SCOPED -- 37 script(s) run, 6 scoped out`. Run at this head, `PYTHONPATH=tests/hastub`:
  - through `GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh` (stopped by the session's 30 min background cap after `features.py`): `env_drift.py --claims-only`, `closure.py selftest`, `validate.py`, `edge.py`, `backtest.py`, `env_drift.py --all`, `arch_score_head.py`, `boost_drift_replay.py`, `optimality.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs` and `features.py` all `ok`.
  - directly, each rc 0: `config_flow_steps.py` `ALL 1007 checks PASSED`, `features_plan.py` `ALL 354 FEATURE CHECKS (PLAN SEAM) PASSED`, `guard_pins.py` `ALL 602 GUARD PIN CHECKS PASSED`, `golden.py` (above), `stress.py` `ALL 123 STRESS CHECKS PASSED`, `entities.py` `ALL 3222 ENTITY CHECKS PASSED`, `features_actuation.py`, `features_model.py`, `features_surface.py`, `features_cycle.py`, `features_dhw.py`, `features_inputs.py`, `manual_plan.py`, `finite_boundary.py`, `assistant.py`, `doc_claims.py` `ALL 474 checks PASSED`, `harness_headers.py`, `typing_ruler.py`, `deployment_shape.py`, `debug_collect.py`, `block_duty.py`, `boost_duration.py`, `cycle_lane.py`, `solar_alignment.py` and `wood_advisor.py`.

## Architecture score

dS +0.0000. The floor change cost `module_excess_loc` +9 as first written (`FAIL module_excess_loc 21601 > 21592 (+9)`). Payments, in order:
- compacting the new branch (one-line docstring, one tuple for floor and setback): +9 -> +3. Taken.
- folding `_comfort_pair`'s duplicated holiday and weekend overrides into one override tuple each: +3 -> -7. Taken. It removes duplication, it is behaviour-neutral (Null control), and the budget is re-recorded down.
- moving the holiday floor into `_comfort_pair`'s return: not taken. It would widen a private four-tuple that `get_comfort_temp` and `get_temp_bounds` both unpack, to save no line.

No raise.

## Unpinned sites

`prepr.sh` step 6d lists the diff's added `optimizer.py` sites that have no ledger row. It found 7. Each is `custom_components/`, the lane `mutation-autofix` mutates and pins (`ci-autofix.md`):

- custom_components/heatpump_optimizer/optimizer.py:3062 BOOLOP: pinned by mutation-autofix. The `_comfort_pair` weekend guard: its pre-refold twin's BOOLOP and CMP_BOUND rows were killed by tests/features.py, and those rows were dropped here as stale.
- custom_components/heatpump_optimizer/optimizer.py:3062 CMP_BOUND: pinned by mutation-autofix, as above.
- custom_components/heatpump_optimizer/optimizer.py:3062 GUARD_OFF: pinned by mutation-autofix, as above.
- custom_components/heatpump_optimizer/optimizer.py:3086 CMP_BOUND*2: pinned by mutation-autofix. `daytime = start <= hour < end`, the day/night split the pre-change `if start <= hour < end:` rows pinned.
- custom_components/heatpump_optimizer/optimizer.py:3089 GUARD_OFF: pinned by mutation-autofix. Killed by tests/entities.py, `3 of 3221 ENTITY CHECKS FAILED` by hand (Mutation proof).
- custom_components/heatpump_optimizer/optimizer.py:3090 CLAMP_DROP: pinned by mutation-autofix. Killed by tests/entities.py's "a holiday target above the floor leaves the floor: (19.5, 23.0) at a 21 C holiday noon": with `floor = setback` the block reads `(21.0, 23.0)` and fails, and at the head `(19.5, 23.0)` passes (the block exec'd against the mutated and the restored `optimizer.py`).
- custom_components/heatpump_optimizer/optimizer.py:3091 RETURN_DEL: pinned by mutation-autofix. `get_temp_bounds` returning None breaks every bound build.

`python3 tests/mutation_table.py --pin-killed --base origin/main` was run first. It refused on the 16 stale rows, which were dropped in `d32044aaaf`. Its re-run reached the `tests/entities.py` baseline (1319 s, after `tests/features.py` 1655 s). The session's 2 h background limit then stopped it, so it wrote no pin (Friction).

## Red checks

- `tests / mutation`: predicted red at this head by `prepr.sh` (`PREDICT tests / mutation ADDED UNPINNED`, the 7 sites under Unpinned sites). Caused by this PR: the repair adds those lines, and `--pin-killed` could not finish here. `mutation-autofix` pins killed `custom_components/` mutants on the pull request (`ci-autofix.md`). Cheaper detector: `prepr.sh` step 6d already predicts it locally in seconds and did so here. No further countermeasure: the pin itself costs a mutant run per driver, which is the CI lane's job.
- `tests / coverage-ratchet`: red at `d7441b3546` (job log: `Unable to download artifact(s): Artifact not found for name: coverage-json`). The upstream coverage job published no artifact at that head, so the ratchet had nothing to read; no line of this diff is reached. Not caused by this PR; the ratchet re-runs at this head.
- `tests / fast (3.14)`: red at `3c37b3d742` (shard 4/4, job log `FAILED python3 tests/doc_claims.py`), the comment ratchet's REFUSE of the sentence this PR added. Caused by this PR, and fixed at `3b0f4a0d43` by the comment split. This head's ratchet result is in Figures. Cheaper detector: `comment_ratchet.gate` runs in seconds and already exists, and this head ran it before each push.

## Forward-carry

none

## Friction

- dev/governance/rules/ci-autofix.md: cost: at `cc059ebd50a0c3404ec2d6a815ea59a9e85e3755`, `python3 tests/mutation_table.py --pin-killed --base origin/main` was stopped by this seat's 230 s bound during driver baselines, as at the previous head. This delta adds no production line, and the head carries the bot's pin commit. Carry: dismissed: no new site, and the CI lane pins.
- dev/governance/rules/gate-scoping.md: cost: prepr was run with `PREPR_SKIP_CLOSURES=1` (owner ruling, triage s6-batch194 P616), and closures-autofix covers the pull request. Carry: dismissed: owner-ruled.
- dev/governance/roles/fixer.md: contradiction: the seat's role text says `git config user.name hpo-fixer`, while the brief's standing terms say `tvofi`. The commits carry `hpo-fixer` / `70032254+tvofi@users.noreply.github.com`, the seat text's pinning. Carry: dismissed: the email is the same, and the seat text is the later and more specific instruction.
- dev/governance/roles/fixer.md: cost: `mutant_run.py --probe` with the default `--copy-tree` reads `VACUOUS rule B` for any killing check that runs `git` (here `tests/entities.py`), because the archive copy has no `.git`. `--in-place` measures it at about 3x the time. Carry: dismissed: `--in-place` exists for this case.
- dev/governance/rules/ci-autofix.md: cost: `mutation_table.py --pin-killed` runs every changed-line mutant through each driver whose closure holds `optimizer.py`. Its baselines alone took `tests/features.py` 1655 s and `tests/entities.py` 1319 s here, and the session's 2 h background limit stopped it before any pin. The 7 sites are left to `mutation-autofix`. Carry: dismissed: the CI lane exists for this, and the brief's pre-handoff step was run and recorded.
- dev/governance/rules/gate-scoping.md: cost: `GATE_SCOPE=auto bash tests/run.sh` over 37 scripts outran the session's 30 min background cap after `features.py` (1210 s alone). The rest ran script by script in a second worktree at the same head. Carry: dismissed: CI is the authority, and scoped prepr is the owner-ruled local gate.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

