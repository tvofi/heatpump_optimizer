Fix review: blocked 221809091e1037ea0ab4f58f7a372d3a6dd6fa21 mutation-vacuous: wood_fuel.py:477 kw-half (kw_overflow never overflows kw)

Round: 1
PR: #4811 (fix/r12-seam-inputs-guards)
Head: 221809091e1037ea0ab4f58f7a372d3a6dd6fa21
Base: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7
Origin main at review: 6a1fe3af14d0c81c58bdd56efb20f7ace009b00e
Group: R12-SEAM-inputs-guards (#4501, #4503, #4691, #4720, #4723)

## Blocking finding

`custom_components/heatpump_optimizer/wood_fuel.py:477` adds:

    if not math.isfinite(wood_sek) or not all(math.isfinite(v) for v in kw):
        return INVALID_WOOD_SLOTS, None, 0.0

The test arm added to cover the `kw` clause (`tests/features.py:61620`, key `"kw_overflow"`) passes:

    {"wood_slots": [{"liters": 1e308, "start": _g8_s0, "end": _g8_s1}]}

with `_G8_W_OK` (`price = 1200.0`, 2-hour window `_G8_WSTAMPS[1].._G8_WSTAMPS[3]`). On that input:
- `kw` is `[0.0, 7.124999999999999e+307, 7.124999999999999e+307, 0.0, 0.0, 0.0]` (`all(math.isfinite(v) for v in kw)` is `True`)
- `wood_sek` is `inf` (`math.isfinite(wood_sek)` is `False`)

So `"kw_overflow"` triggers the `wood_sek` clause, never the `kw` clause. Deleting `or not all(math.isfinite(v) for v in kw)` from `wood_fuel.py:477` (targeted hand-written mutant `4503_sim_kw_half_dropped`) returned `SURVIVED (rc=0)` on the `#4503` check extracted from `tests/features.py`. `git grep -n simulate_wood_slots tests/` confirms no other test file calls `simulate_wood_slots`.

The `kw` clause is reachable and non-equivalent: with `price = 1.0`, `liters = 1e307`, and a 1-second slot (`stamps[1]` to `stamps[1] + 1s`), `wood_sek = 1e+304` (finite) while `kw = [0.0, inf, 0.0, ...]` (non-finite), returning `('invalid_wood_slots', None, 0.0)`.

Fix: make `"kw_overflow"` use a finite `wood_sek` and overflowing `kw` (for example `price = 1.0`, `liters = 1e307`, 1-second duration), so dropping `or not all(math.isfinite(v) for v in kw)` fails `tests/features.py`.

## Step verification

0. Role contract currency: `git diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...origin/main -- dev/governance/roles/` is empty.
1. Mutation proof:
   - `tools/audit/seat/mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD --mutant 'custom_components/heatpump_optimizer/inputs.py:1369 LINE_REVERT' --cmd 'python3 tests/features_inputs.py'`:
     `PROOF custom_components/heatpump_optimizer/inputs.py:1369 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
   - Targeted hand-written mutants on `inputs.py` (against `R12-SEAM-inputs-guards` section of `tests/features_inputs.py`): all added/changed guards killed, including `4720_setpoint_step_CMP_BOUND_901cc8a6`, `4723_read_state_GUARD_OFF_9ebc2cb3`, `4691_read_RETURN_DEL_1254`, `4691_read_state_RETURN_DEL_1308`, `4691_begin_recorded_GUARD_OFF_1425`, `4691_begin_recorded_no_record_1426`, `4691_read_room_records_too`, `4691_read_entity_state_records_too`, `4501_price_none_guard`, `4501_price_isfinite`, `4501_model_units_isfinite`, `4501_read_power_*`, `4501_read_flow_*`. Equivalent survivors: `4691_read_LINE_REVERT_1254` and `4691_read_state_LINE_REVERT_1308` (`_begin_recorded` already calls idempotent `reader.health.record(reading)`). Pre-existing / masked survivors: `4501_model_units_pre_isfinite` (masked on °C by line 964; predates PR via #1297) and `4723_read_bool_GUARD_OFF_2997b054` (listed in `tests/mutation_survivors.json` as `debt:D3-s2`).
   - Targeted hand-written mutants on `wood_fuel.py` (against `#4503` block from `tests/features.py`): 12 killed, 1 non-equivalent survivor (`4503_sim_kw_half_dropped`, blocking finding above). See `evidence/mutants-targeted.txt`.
2. Finder harnesses (archived from `origin/r12pre/find/*` outside the tree; all sha1s match PR body):
   - `#4501` `energy_unit_overflow.py` (`d973abf2f7979a6665617cf66234410f49c302c8`): baseline `nonfinite_published=1`, `control_nonfinite_published=0`; head `nonfinite_published=0`, `control_nonfinite_published=0`.
   - `#4503` `wood_nonfinite.py` (`0ce71a5996d90652ae2d9af1957556542e834581`): baseline `nonfinite_answers=2`, `raised=1`, `wood_nan_steps=8`, `null_arm_nonfinite=0`; head `nonfinite_answers=0`, `raised=0`, `wood_nan_steps=0`, `null_arm_nonfinite=0`.
   - `#4720` `d3s2_probe.py setpoint_zero_step` (`02b196873e677e06f021ca121470cc2d68840ef4`): baseline `setpoint_step=1.0, on_entity_grid_21_3=21.0, exception=none`; baseline `--mutant` `setpoint_step=0.0, on_entity_grid_21_3=None, exception=ZeroDivisionError`; head `setpoint_step=1.0, on_entity_grid_21_3=21.0, exception=none`.
   - `#4723` `d3s2_probe.py mode_state_text` (`02b196873e677e06f021ca121470cc2d68840ef4`): baseline `unconfigured_text_is_none=1 ok=0`; baseline `--mutant` `unconfigured_text_is_none=0 ok=0`; head `unconfigured_text_is_none=1 ok=0`.
   - `#4691` `m7_prototype.py` (`78b7a1a62d75123c2525a07e00f0266f7d204fc2`) + `m7_p3_inputs_recorded_begin.patch` (`eff6d9a0ddbdb84183528dd893c948a189917ab6`): baseline `duplication_copies 9->8 literal_clone_copies 107->107 shape_copies 29->29 coord_footprint 2520->2520`; null `9->9`.
3. Null controls: reproduced across all five harnesses.
4. Claim files: `git diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD -- tests/golden/` is empty; no golden or claim file modified.
5. Versions: `VERSION=11.0.0`, `manifest.json=11.0.0`, `RELEASE_NOTES.md` heading=`## v11.0.0`; all untouched.
6. Seam enumeration and D12: both PR grep rules re-run cleanly. All `normalize_*` sites in the stated rule are covered or dispositioned; `wood_fuel.simulate_wood_slots` call tree uses `finite_float`, `try ... except OverflowError`, and post-conversion finiteness checks (except the unexercised `kw` clause test noted above). See non-blocking notes for siblings outside the stated rules.
7. Head SHA: PR `headRefOid` re-read as `221809091e1037ea0ab4f58f7a372d3a6dd6fa21` prior to publish.
8. Figures re-derived:
   - `tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.3570 IMPROVES` (`duplication_copies 9 -> 8  +1.3570`)
   - `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`duplication_copies 2 <= 2`, `class_excess_loc 16437 <= 16437`, `module_excess_loc 21584 <= 21584`)
   - `tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
   - `tests/features_inputs.py`: `ALL 170 FEATURE CHECKS (inputs) PASSED`
9. Committed harnesses: none of the five finder harnesses are committed in tree; re-run from `origin/r12pre/find/*` archive exports outside the worktree.
10. Forward-carry: PR body declares `none`.
11. Red checks on head `221809091e1037ea0ab4f58f7a372d3a6dd6fa21` (CI run `50880213037`):
    - `tests / mutation`: FAILURE on 18 `ADDED UNPINNED` sites (declared in PR body under `## Unpinned sites` and `## Red checks` for `mutation-autofix`).
    - `governance / env-matrix`: FAILURE on `since-ref` reporting merged PR `#4797` (`ea0227a431`), which landed on `origin/main` after PR base `8178ae9f36`.
    - `tests / nightly-status`: FAILURE on pre-existing dispatched nightly run `50715060230` (`2026-12-21T02:33:15+00:00`, head `924c213`).
    - Pending at review snapshot: `tests / closures`, `tests / coverage`, `tests / fast (3.14, 1-4/4)`, `tests / mutation-pins (1-4)`, `tests / arch-instrument`.
    - Passed at review snapshot: `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `cancel-superseded`, `CodeQL` (+ 3 language jobs), `governance / instrument-self-tests`, `governance / policy-docs`, `governance / wave-script`, `hassfest / hassfest`, `prelude`, `tests / briefs`, `tests / browser`, `tests / closure-scope`, `tests / typing`, `validate / validate-hacs`.
12. Head re-read: confirmed unchanged at `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`.
13. Conflict check: `git merge-tree --write-tree origin/main HEAD` exits `0` (`09503214e31e3c7e6c88b59e558a7f47bfa4060e`).
14. Metric-gamed check: `duplication_copies` `3 -> 2` (`tests/structure.py`) and `9 -> 8` (`archscore`) are earned by moving the duplicated `_begin` + `if state is None: return self.health.record(reading)` prologue from `InputReader.read` and `InputReader.read_state` into module-level `_begin_recorded`. `InputReader` stays at 299 lines (`<= 300`).
15. Architecture: matches the `R12-SEAM-inputs-guards` brief (`ADR-R12-002` summary on `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`). No budget raises.
16. Actuator write refusal: none added.

## Notes (non-blocking)

Note: root-cause-unrecorded: `governance / env-matrix` failed on `since-ref` for `#4797` (`ea0227a431`), merged to `origin/main` after this PR's base `8178ae9f36`; unanswered in PR body.
Note: root-cause-unanswered: `tests / nightly-status` failed on dispatched run `50715060230` (head `924c213`: `mutation-ledger-plan`, `mutation-nightly`, `nightly-ha`); unanswered in PR body.
Note: class-sibling: `wood_fuel.py:183-184` (`wood_fuel_ready`) still uses raw `float(...)` without `math.isfinite`, so `price="inf"` yields `wood_fuel_ready == True` and `wood_fuel_sek_per_kwh == inf` (when `CONF_VALVE_OUTLET_TEMP_ENTITY` is set). Outside `#4503`'s stated `simulate_wood_slots` call-tree rule.
Note: class-sibling: `scenario_offer.py:517-522` (`float(val) * scale_p`) and `scenario_offer.py:558-560` (`raw_v * scale_r * ctx.vat + ctx.surcharge`) check finiteness before multiplying by `scale_p`/`scale_r` (`normalize_price_per_kwh(1.0, ...)`). Outside the PR's stated `normalize_*` rule; `price_model.py:843` already filters non-finite results after scaling.
Note: class-sibling: `external_heat.py:79-80` (`reading_of`) returns `True` (not `None`) for `(1e306, "MW")` because `inf > EXTERNAL_HEAT_POWER_ON_KW` is `True`; dispositioned in PR body as returning `bool | None`.
Note: class-sibling: `inputs.py:1261` (`InputReader.read`) catches `(TypeError, ValueError)`, not `OverflowError` on a raw huge `int` (`10 ** 400`); pre-existing and HA states are strings (`float("1" + "0"*400)` becomes `inf`, caught by `isfinite`).

## Results

RESULT verdict=blocked
RESULT pr=4811
RESULT head=221809091e1037ea0ab4f58f7a372d3a6dd6fa21
RESULT base=8178ae9f363ace2c6a66a59ee2322d0c08012cb7
RESULT block_class=mutation-vacuous
RESULT nonfinite_published_baseline=1 fields
RESULT nonfinite_published_head=0 fields
RESULT wood_nonfinite_answers_baseline=2 arms
RESULT wood_nonfinite_answers_head=0 arms
RESULT wood_raised_baseline=1 arms
RESULT wood_raised_head=0 arms
RESULT wood_nan_steps_baseline=8 steps
RESULT wood_nan_steps_head=0 steps
RESULT setpoint_zero_step_baseline_mutant=ZeroDivisionError
RESULT setpoint_zero_step_head=1.0
RESULT mode_state_text_baseline_mutant=0
RESULT mode_state_text_head=1
RESULT m7_duplication_copies=9->8
RESULT archscore_ds=+1.3570 IMPROVES
RESULT structure_duplication_copies=2
RESULT features_inputs=170/170
RESULT wood_kw_half_mutant=SURVIVED
RESULT merge_tree_rc=0
