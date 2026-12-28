Batch M joins two independently reviewed (`Fix review: merge`) production heads onto `origin/main` at `4d5b96bb01332597d49d4138b425ee278c4b6766`, merges `origin/main` through `555db4e38bb400f5d30012912511ef78b0aa6c05` alongside `closures-autofix` commit `3d76b3778c5e0204bac17814ff7976912f085a21`, and repairs the isolated test/ratchet/claim gaps surfaced by CI run `52173575374`.

Included groups:

| group | reviewed head | verdict | merged by |
|---|---|---|---|
| `R12-OWNER-DISINFECTION-CYCLE` (r9) | `d1edc0c7ddf82033ed18390735b85ee1192c1fc0` | `Fix review: merge` (0 blockers) | `7daa0aa25c` |
| `R12-SIMPLIFY-P09` (r2) | `a0043a2753906462065ee0d798c45212ae59ec54` | `Fix review: merge` (0 blockers) | `3af8c70018` |

Excluded group:

- `R12-OWNER-LEARNED-EDITS` (`c933d1ed11af7d19d9fa02c03f1c772567c0d284`, `Fix review: merge`, 0 blockers): excluded because joining it alongside `R12-OWNER-DISINFECTION-CYCLE` failed `tests/structure.py` (`FAIL name_kept_members 35 > 34 (+1)`). Neither branch breaches alone (no class on `4d5b96bb01332597d49d4138b425ee278c4b6766` defines `async_restore`), but joined together both `TankMemory.async_restore` (`custom_components/heatpump_optimizer/tank_memory.py:142`) and `StandbyCooling.async_restore` (`custom_components/heatpump_optimizer/dhw_learning.py:288`) exist, turning the untyped `self._ctx.tanks.async_restore` call at `custom_components/heatpump_optimizer/coordinator.py:3249` into a new name-kept member. No structure budget was raised.

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `origin/main` (`555db4e38bb400f5d30012912511ef78b0aa6c05`). `tests/golden/claimed_drift.txt` claims the six `coord_*` scenarios for `dhw_legionella_last_confirmed` (`R12-OWNER-DISINFECTION-CYCLE`) under `claims-for: 11.3.2`, matching the structural null leaves in `tests/golden/coord_{all_features,dhw,grid_fee,minimal,pv_forecast_sensor,two_zone}.json`.

`tests/structure_budgets.json` lowers three rows relative to `555db4e38bb400f5d30012912511ef78b0aa6c05` (`inherited_excess_loc` 765 -> 763, `max_class_loc` 6558 -> 6555, `module_excess_loc` 19661 -> 19601) and raises none (`class_excess_loc 15335 <= 15335`).

Repairs stacked on `#4970`:

- `9dbb258896038130b0b56a57b10b79bb3c32ee82`: split the 42-word docstring sentence in `LegionellaGuard.async_track_cycle` (`comment_ratchet.py`), replace the walrus `if (changed := ...):` at `legionella.py:652` with two statements so `GUARD_OFF` parses (`D3-s3-01`), add the two structural null leaves for `dhw_legionella_last_confirmed` to the five remaining `coord_*.json` fixtures, and claim all six `coord_*` scenarios in `tests/golden/claimed_drift.txt`.
- `9bb6a08fcda25742c325fab395099b93a2b22566` (before merge `02f5de1cb3890146671c9102a08774374602eca8`): restore `@boost_peak.setter` on `LegionellaGuard` alongside `@boost_active.setter` and `@boost_started.setter` (paying the span inside `LegionellaGuard` so `class_excess_loc` stays at `15335 <= 15335`), and restore the `R12-OWNER-DISINFECTION-CYCLE` test updates omitted during single-group isolation in `tests/features_inputs.py` (`_sb_guard` overdue-period save accounting and `_sb_short` shortfall log wording) and `tests/features.py` (`R10-BUFFER-OPENLOOP` modelled vs unmodelled empty-trajectory stand-in, overdue-notice clear/create sequence, `0.5 K` hold-margin shortfall boundary at `59.2 °C` vs `59.6 °C`, `counted_from`/`anchor` store restoration and timezone bounding, and `_g5_cycle`/mode-block follower checks).
- `02f5de1cb3890146671c9102a08774374602eca8`: merge `origin/main` (`555db4e38bb400f5d30012912511ef78b0aa6c05`), unioning conflicts in `README.md` (unload actuator restoration + 23 `.storage/` files), `custom_components/heatpump_optimizer/store_schema.py` (`LegionellaGuard.async_load` comment + `whole=_CONFIRMED`), `docs/configuration.md`, and `docs/how-it-works.md`, and regenerating `dev/audit/rounds/round4/D6/claims.{json,md}`.

## Head

`02f5de1cb3890146671c9102a08774374602eca8`

## Mutation proof

Each included group carries its own reviewed mutation proof at the reviewed SHA above, and `@boost_peak.setter`'s `GUARD_OFF` is killed by `_sb_short` in `tests/features_inputs.py` (`g.attempt_peak == 50.0` vs `None`). Verification checks run on the merged tree `02f5de1cb3890146671c9102a08774374602eca8` against `origin/main` (`555db4e38bb400f5d30012912511ef78b0aa6c05`):

- `python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (0 breaches; 25/25 budget checks ok; `class_excess_loc 15335 <= 15335`, `name_kept_members 34 <= 34`, `inherited_excess_loc 763 <= 763`, `max_class_loc 6555 <= 6555`, `module_excess_loc 19601 <= 19601`).
- `python3 -I tests/comment_ratchet.py --base origin/main`: `comment_ratchet: OK` (exit 0).
- `python3 -I tests/closure.py no-copies`: passed (exit 0).
- `python3 -I tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (exit 0).
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `RESULT claims_stale=0 claims` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 486 checks PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 380 FEATURE CHECKS (inputs) PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 198 FEATURE CHECKS (DHW SEAM) PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 663 GUARD PIN CHECKS PASSED` (exit 0).
- `tools/audit/seat/features_block.py` across all six affected `tests/features.py` blocks (`R10-BUFFER-OPENLOOP`, `v5.1.10` overdue & free-disinfection gap, `W5-G8 f` legionella store, `#1067 W1067-G5` disinfection switch, `D1-s3-01` & naive-instant zone bound) plus `R12-SIMPLIFY-P09`'s `tests/features_plan.py` block: all passed (exit 0), and all 3627 generated mutants across the 17 touched production `.py` files parse under `ast.parse` (`0 unparseable`).
- `PYTHONPATH=tests/hastub python3 -I tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against 555db4e38bb4`; 216 unpinned-site lines expanding to the exact 218 added unpinned site(s) listed below under `## Unpinned sites`.

## Null control

The base commit `555db4e38bb400f5d30012912511ef78b0aa6c05` contains neither `R12-OWNER-DISINFECTION-CYCLE` nor `R12-SIMPLIFY-P09`. Without `@boost_peak.setter`, `tests/features_inputs.py` raises `AttributeError: property 'boost_peak' of 'LegionellaGuard' object has no setter` in `_sb_short`; without the unmodelled-buffer arm (`mixing_valve_mode="none"`), `R10-BUFFER-OPENLOOP` verifies that `TankMemory.stand_in` assumes `buffer_room_temp` (`20.0 °C`, unpublished) only when the buffer is modelled and leaves an unmodelled buffer at `40.0 °C`.

## Unpinned sites

All 218 added unpinned site(s) confirmed by `PYTHONPATH=tests/hastub python3 -I tools/pr/ci_predict.py --base origin/main` at `02f5de1cb3890146671c9102a08774374602eca8` against `555db4e38bb400f5d30012912511ef78b0aa6c05` (216 lines, two `*2`; 0 stale pins; `mutation-autofix` pins killed sites after the push):

- `custom_components/heatpump_optimizer/boost.py:1112 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:1112 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:429 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:437 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:438 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:438 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:440 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:51 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:68 CONST`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:86 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:94 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:118 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:122 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:125 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:125 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:127 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:131 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:131 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:172 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:181 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:183 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:185 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:187 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:189 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:191 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:193 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:196 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:198 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:200 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:202 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:204 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:253 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:253 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:253 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:255 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:255 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:256 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:257 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:259 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:265 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:273 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:273 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:278 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:280 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:280 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:374 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:383 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:387 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:393 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:397 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:406 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:421 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:426 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:426 CMP_BOUND*2`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:426 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:435 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:439 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:440 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:445 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:476 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:476 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:518 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:521 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:522 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:532 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:534 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:537 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:539 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:542 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:547 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:554 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:568 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:568 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:569 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:585 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:591 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:593 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:595 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:597 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:599 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:601 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:603 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:603 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:629 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:631 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:653 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:655 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:660 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:671 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:671 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:687 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:691 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:697 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:705 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:716 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:722 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:732 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:738 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:738 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:746 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:746 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:746 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:751 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:756 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:758 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:835 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:836 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:836 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:875 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:876 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:876 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:879 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:879 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:32 CONST`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:37 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:69 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:73 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:77 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:80 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:128 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:129 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:141 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:157 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:174 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:174 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:182 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:182 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:201 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:202 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:211 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:216 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella_notices.py:227 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1985 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1985 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:21 CONST`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:22 CONST`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:24 CONST`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:40 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:46 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:46 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:75 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:78 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:78 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:80 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:82 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:86 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:86 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:91 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:96 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:96 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:96 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:100 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:100 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:104 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:106 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:108 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:110 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:112 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:114 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:116 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:141 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:141 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:159 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:159 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:160 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:163 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:164 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:166 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:169 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:171 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:171 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:172 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:179 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:185 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:191 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/running_cycle.py:195 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/sensor.py:1253 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:25 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:33 CONST`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:35 CONST`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:69 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:73 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:78 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:78 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:79 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:81 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:93 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:96 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:98 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:116 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:118 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:121 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:126 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:140 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:152 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:155 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:162 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:167 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:167 CMP_BOUND*2`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:171 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:185 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:187 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:187 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:191 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:195 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:201 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:202 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:205 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:207 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:219 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:226 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:228 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:962 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:962 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:2065 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:2067 RETURN_DEL`: left to `mutation-autofix`

## Figures

`none`

## Red checks

- `tests / closures` at `91045f438c3645d92c8d551894c1d8bcae47fa06`: `UNDER-SCOPED` on the newly added modules and harnesses; repaired by `closures-autofix` in `3d76b3778c5e0204bac17814ff7976912f085a21` (merged into `02f5de1cb3890146671c9102a08774374602eca8`). Process state `(b)`: `tests/closure.py` was not re-derived on Linux after the batch join; cheaper detector is `tests/closure.py` on Linux (~10 s standing cost), and `ci-autofix.md` delegates closure recording to `closures-autofix`.
- `tests / fast (3.14, 2/4)` at `91045f438c3645d92c8d551894c1d8bcae47fa06`: failed in `tests/features_inputs.py` (`_sb_guard` overdue-period save count, missing `@boost_peak.setter` on `LegionellaGuard`, and `_sb_short` shortfall log wording); repaired in `02f5de1cb3890146671c9102a08774374602eca8`. Process state `(b)`: single-group isolation (`32a6b5352b15`) ran `tests/features_dhw.py` and `tests/features_plan.py` without `tests/features_inputs.py`; cheaper detector is `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` (~15 s standing cost on an unloaded seat).
- `tests / fast (3.14, 3/4)` at `91045f438c3645d92c8d551894c1d8bcae47fa06`: failed on 9 checks in `tests/features.py` (`:2229`, `:41417`, `:42190`, `:60665`, `:60676`, `:63273`, `:63307`, `:69703`, `:69978`) whose test updates from `handoff/r12-owner-disinfection-cycle-ready` (`d95d8286f6de`) and `bda1f1424ef0` were omitted during single-group isolation (`32a6b5352b15`); repaired in `02f5de1cb3890146671c9102a08774374602eca8`. Process state `(b)`: the touched seam blocks in `tests/features.py` were not re-run after isolation; cheaper detector is `python3 tools/audit/seat/features_block.py` over the changed seam blocks (~10 s standing cost per block).
- `tests / fast (3.14, 4/4)` at `91045f438c3645d92c8d551894c1d8bcae47fa06`: failed in `tests/doc_claims.py` (`comment_ratchet` 42-word docstring sentence in `legionella.py:500`), `tests/env_drift.py` (five `coord_*.json` fixtures missing the structural `dhw_legionella_last_confirmed` null leaves and `claimed_drift.txt` claims), and `tests/entities.py` (`D3-s3-01` unparseable `GUARD_OFF` mutant on walrus `if (changed := ...):` at `legionella.py:652`); repaired in `9dbb258896038130b0b56a57b10b79bb3c32ee82`. Process state `(b)`: those fast-gate detectors were not run after the post-isolation review edits; cheaper detectors are `python3 -I tests/comment_ratchet.py --base origin/main`, `python3 -I tests/env_drift.py --claims-only origin/main`, and `ast.parse` over `mutation_table.candidates` (~5 s combined standing cost).
- `tests / mutation` and `tests / mutation-autofix` at `91045f438c3645d92c8d551894c1d8bcae47fa06` and `3d76b3778c5e0204bac17814ff7976912f085a21`: `tests / mutation` is expected red on the added unpinned site(s) listed under `## Unpinned sites` (0 stale pins), and `tests / mutation-autofix` failed because the walrus `GUARD_OFF` mutant at `legionella.py:652` was unparseable (repaired in `9dbb258896038130b0b56a57b10b79bb3c32ee82`, all 3627 mutants across touched `.py` files verified parseable). The cheaper detector is `python3 -I tests/mutation_table.py --scope changed --base origin/main --max 0` plus `ast.parse` over `mutation_table.candidates` (~5 s standing cost).
- `pr-contract / pr-contract` and `gate` at `91045f438c3645d92c8d551894c1d8bcae47fa06`: `pr-contract / pr-contract` failed because the required checks that went red at `91045f438c3645d92c8d551894c1d8bcae47fa06` were not yet answered in `## Red checks`, and `gate` aggregates the required checks above; cheaper detector is `bash tools/pr/prepr.sh --body-check` (~2 s standing cost).
- `code-scanning alert 89 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (untouched by Batch M).
- `code-scanning alert 90 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (untouched by Batch M).

## Forward-carry

`none`

## Approval

`n/a: no policy file is changed.`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
