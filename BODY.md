Batch M joins two independently reviewed (`Fix review: merge`) production heads onto `origin/main` at `4d5b96bb01332597d49d4138b425ee278c4b6766`, then merges `origin/main` at `9b4f4fb45d4dd7417371791391c03f9001b3b253` into `3af8c70018173a9f19337e395cfb160275b9fdf3` at `63820ee01450289942ad9a87407a009db430869b`.

Included groups:

| group | reviewed head | verdict | merged by |
|---|---|---|---|
| `R12-OWNER-DISINFECTION-CYCLE` (r9) | `d1edc0c7ddf82033ed18390735b85ee1192c1fc0` | `Fix review: merge` (0 blockers) | `7daa0aa25c` |
| `R12-SIMPLIFY-P09` (r2) | `a0043a2753906462065ee0d798c45212ae59ec54` | `Fix review: merge` (0 blockers) | `3af8c70018` |

Excluded group:

- `R12-OWNER-LEARNED-EDITS` (`c933d1ed11af7d19d9fa02c03f1c772567c0d284`, `Fix review: merge`, 0 blockers): excluded because joining it alongside `R12-OWNER-DISINFECTION-CYCLE` failed `tests/structure.py` (`FAIL name_kept_members 35 > 34 (+1)`). Neither branch breaches alone (no class on `4d5b96bb01332597d49d4138b425ee278c4b6766` defines `async_restore`), but joined together both `TankMemory.async_restore` (`custom_components/heatpump_optimizer/tank_memory.py:142`) and `StandbyCooling.async_restore` (`custom_components/heatpump_optimizer/dhw_learning.py:288`) exist, turning the untyped `self._ctx.tanks.async_restore` call at `custom_components/heatpump_optimizer/coordinator.py:3249` into a new name-kept member. No production code was edited and no structure budget was raised.

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `9b4f4fb45d4dd7417371791391c03f9001b3b253`.

`tests/structure_budgets.json` lowers three rows relative to `9b4f4fb45d4dd7417371791391c03f9001b3b253` (`inherited_excess_loc` 765 -> 763, `max_class_loc` 6558 -> 6555, `module_excess_loc` 19661 -> 19601) and raises none.

Merge with `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`): cleanly unioned conflicts in `custom_components/heatpump_optimizer/coordinator.py` (`dhw_learning` and `legionella` imports) and `tests/entities.py` (`_R11_CL_REGISTRY` entries); `tests/structure_budgets.json` and `tests/closures.json` auto-resolved via the ledger merge driver.

## Head

`63820ee01450289942ad9a87407a009db430869b`

## Mutation proof

Each included group carries its own reviewed mutation proof at the reviewed SHA above. Verification checks run on the merged tree `63820ee01450289942ad9a87407a009db430869b` against base `9b4f4fb45d4dd7417371791391c03f9001b3b253`:

- `python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (0 breaches; 25/25 budget checks ok, 115 counting rules ok; `name_kept_members 34 <= 34`, `inherited_excess_loc 763 <= 763`, `max_class_loc 6555 <= 6555`, `module_excess_loc 19601 <= 19601`).
- `python3 -I tests/closure.py no-copies`: passed (exit 0).
- `python3 -I tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 663 GUARD PIN CHECKS PASSED` (exit 0).
- `python3 -I tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d`; 215 unpinned-site lines expanding to the exact 217 added unpinned site(s) listed below under `## Unpinned sites`.

Earlier checks on the pre-merge joined tree `3af8c70018173a9f19337e395cfb160275b9fdf3` against `4d5b96bb01332597d49d4138b425ee278c4b6766`:

- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 198 FEATURE CHECKS (DHW SEAM) PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 502 FEATURE CHECKS (PLAN SEAM) PASSED` (exit 0).
- `python3 -I tests/mutation_table.py --scope changed --base origin/main --max 0`: exit 1, 0 stale pins, 471 unpinned site(s) vs 254 at base `4d5b96bb01332597d49d4138b425ee278c4b6766` (217 added).

## Null control

The base commit `4d5b96bb01332597d49d4138b425ee278c4b6766` contains neither `R12-OWNER-DISINFECTION-CYCLE` nor `R12-SIMPLIFY-P09`. The three-member trial join `5c7583af04ccb6527e551f95dae62d35e8248553` (including `R12-OWNER-LEARNED-EDITS`) fails `python3 -I tests/structure.py` with `FAIL name_kept_members 35 > 34 (+1)` because both `TankMemory` and `StandbyCooling` define `async_restore`.

## Unpinned sites

All 217 added unpinned site(s) confirmed by `python3 -I tools/pr/ci_predict.py --base origin/main` at `63820ee01450289942ad9a87407a009db430869b` against `9b4f4fb45d4dd7417371791391c03f9001b3b253` (215 lines, two `*2`; 0 stale pins; `mutation-autofix` pins killed sites after the push):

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
- `custom_components/heatpump_optimizer/legionella.py:377 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:386 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:390 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:396 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:404 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:419 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:424 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:424 CMP_BOUND` (1/2): left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:424 CMP_BOUND` (2/2): left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:424 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:433 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:437 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:438 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:443 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:474 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:474 GUARD_OFF`: left to `mutation-autofix`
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
- `custom_components/heatpump_optimizer/legionella.py:652 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:654 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:659 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:670 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:670 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:686 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:690 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:696 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:704 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:715 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:721 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:731 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:737 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:737 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:745 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:745 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:745 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:750 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:755 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:757 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:834 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:835 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:835 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:874 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:875 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:875 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:878 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/legionella.py:878 GUARD_OFF`: left to `mutation-autofix`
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
- `custom_components/heatpump_optimizer/tank_memory.py:167 CMP_BOUND` (1/2): left to `mutation-autofix`
- `custom_components/heatpump_optimizer/tank_memory.py:167 CMP_BOUND` (2/2): left to `mutation-autofix`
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

- `tests / mutation` at `63820ee01450289942ad9a87407a009db430869b`: expected red on the 217 added unpinned site(s) listed under `## Unpinned sites` (0 stale pins); `mutation-autofix` pins killed sites after the push. The cheaper detector is `python3 -I tests/mutation_table.py --scope changed --base origin/main --max 0`, run offline before the push; the standing cost is one inventory scan over the changed files.
- `code-scanning alert 89 (py/redos)`: pre-existing on `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) at `dev/audit/harnesses/mutant_guard.py:193` (untouched by Batch M).
- `code-scanning alert 90 (py/redos)`: pre-existing on `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) at `dev/audit/harnesses/mutant_guard.py:193` (untouched by Batch M).

## Forward-carry

`none`

## Approval

`n/a: no policy file is changed.`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
