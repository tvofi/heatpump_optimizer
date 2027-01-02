# G16 Join Resolution: R13-BLUEPRINTS onto R13 write-door joined

## Parents joined

1. First join commit: `a6e5129298752547e9a1b3650a4873bf462994e5`
   - Parent 1 (`refs/heads/handoff-wip/r13-write-door-joined` at start): `4659d1b464d2b86df87ba0ac6eca4e6ab48cc957`
   - Parent 2 (`refs/heads/handoff-wip/r13-blueprints-2`): `ca34e95a6c09bc54f4516a6024721729587d6b71`
     - `ca34e95a6c` is `11dc3065021fb0aa0bb3648482de4f0effc21466` (named in the brief) merged with `origin/main` at `8cc5845e0bf2db45a17046f6d1accf337c2b1e99` (`#5822` release-bundle, whose branch tip `3b8949d5fea4` was already an ancestor of `4659d1b464`).
     - `git show --remerge-diff --stat ca34e95a6c` showed only the `tests/features_actuation.py` merge resolution keeping both `#5822` and `R13-BLUEPRINTS` blocks; `git merge-tree` of `4659d1b464` with `11dc306502` vs `ca34e95a6c` differed only in conflict marker labels and that already-merged block. Merging `ca34e95a6c` keeps both `11dc306502` and the live head of `refs/heads/handoff-wip/r13-blueprints-2` as ancestors.
   - Merge base (`4659d1b464` and `ca34e95a6c`): `8e8e37da242ca624f510ee9381482187c02f72ae`.

2. Follow-up merge of moved `refs/heads/handoff-wip/r13-write-door-joined`: `5d8efe31357225fcde9fd5c35ca04e0afd5b821b`
   - Re-fetch before push showed `refs/heads/handoff-wip/r13-write-door-joined` moved from `4659d1b464` to `af587d87d7a325a82ed59e7513e053f143ff5c0d` (3 commits: `c6db39b78e` adding 15 `killed_by` mutation pins for the joined write door, `f2c5d7d70c` updating `dev/audit/rounds/round4/D6/claims.{json,md}` C35 for `day_record.py`, and `af587d87d7` adding `"day_record"` to `HOLD_MODULES` in `tools/audit/product_reads.py`).
   - Auto-merged cleanly with zero conflicts; `git diff a6e5129298 5d8efe3135 -- custom_components/ blueprints/ docs/ tests/*.py tests/golden/ tests/structure_budgets.json tests/closures.json` is empty (0 bytes).
   - Final joined head: `5d8efe31357225fcde9fd5c35ca04e0afd5b821b`.

## Per-conflict resolution

1. `custom_components/heatpump_optimizer/sensor.py` (conflicted in `git merge` and on GitHub)
   - `CurrentPriceSensor.extra_state_attributes` (clean merge): kept `return {"day_rank": self._data().get("price_day_rank")}` from `R13-BLUEPRINTS`.
   - `CurrentSetpointSensor.extra_state_attributes` (conflict): kept `_mapping(...)` guard from `4659d1b464` and dropped the redundant `if self.coordinator.data: ... return {}` wrapper from `ca34e95a6c`, yielding `return zone_setpoint_attributes(_mapping(self._data().get("current_action")))`. With empty or `None` `coordinator.data`, `self._data()` returns `Payload()`, `_mapping(None)` returns `{}`, and `zone_setpoint_attributes({})` returns `{}`. With non-mapping `current_action`, `_mapping(...)` returns `{}`. Matches `CurrentSetpointSensor.native_value` and the deleted mutation pins in `ca34e95a6c` (`CurrentSetpointSensor.extra_state_attributes.GUARD_OFF.ce3645d2.json` and `RETURN_DEL.fc97300a.json`).
   - `CurrentPowerSensor.native_value` (conflict): dropped the redundant `if self.coordinator.data: ... return None` wrapper, yielding `return commanded_power_kw(self._data().get("current_action"))`. With empty or `None` `coordinator.data`, `self._data()` returns `Payload()`, `.get("current_action")` is `None`, and `commanded_power_kw(None)` returns `None`. Matches the deleted mutation pins in `ca34e95a6c` (`CurrentPowerSensor.native_value.GUARD_OFF.ce3645d2.json` and `RETURN_DEL.d7923b87.json`).
   - Read-back: `git diff af587d87d7 5d8efe3135 -- custom_components/heatpump_optimizer/sensor.py` shows only the `CurrentPriceSensor.extra_state_attributes` addition and the two simplified returns; all `_gates = (STEP_IN_FORCE,)` and `_mapping(...)` guards from Parent 1 remain intact.

2. `tests/features_actuation.py` (GitHub conflict against `11dc306502`; auto-merged cleanly against `ca34e95a6c`)
   - Both sides had appended independent blocks at the end of the file (`#5822` crash-recovery checks and `R13-BLUEPRINTS` blueprint checks).
   - Because `ca34e95a6c` already merged `8cc5845e0b`, `git merge` auto-merged `tests/features_actuation.py` with both blocks preserved: `#5822` (`_cr_begun`, `_cr_modes`, `_cr_bound`) followed by `R.section("R13-BLUEPRINTS: each blueprint reads what the integration publishes")`.
   - Verified no duplicate top-level helper definitions introduced by `R13-BLUEPRINTS` (all prefixed `_r13b_` / `_R13b`).

3. `tests/structure_budgets.json` (GitHub conflict; auto-resolved with a double-counted delta by `ledger_merge.py`)
   - `ledger_merge.py` computed `module_excess_loc: 16433` (`16574 + (-136) + (-5)`).
   - Measured on the joined tree via `tests/structure.py`: `module_excess_loc = 16438` (every other row equal to Parent 1).
   - Cause: `4659d1b464` and `ca34e95a6c` both independently removed the same 5 lines in `CurrentSetpointSensor` (`native_value`: -3 lines; `extra_state_attributes`: -2 lines relative to `8e8e37da24`). Summing both branch deltas double-counted those 5 lines.
   - Resolution: restored `4659d1b464`'s `tests/structure_budgets.json` verbatim (`module_excess_loc: 16438`, `recorded_at: 4a56951fdb79024aee6ab0f2222a0be2eccc716f`, matching `origin/main` `307d9a2dff`'s `recorded_at`). No budget was raised relative to `4659d1b464` / `af587d87d7` (`16438`) or `origin/main` (`16574`).

4. `tests/golden/claimed_drift.txt` (refused by `claimnotes` merge driver because both sides added claims for the same six `coord_*` scenarios)
   - Kept both sides' claim lines for `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, and `coord_two_zone`: Parent 1's `waiting_for` / no-plan facts lines and Parent 2's `R13-BLUEPRINTS` `day_rank` lines.
   - `tests/env_drift.py`'s `parse_claim_map` preserves multiple bare lines per scenario.
   - Read-back on all six `tests/golden/coord_*.json` files confirmed each auto-merged cleanly, keeping Parent 1's `waiting_for` / no-plan changes and adding only `"price_day_rank": 0.0` and `current_price.extra_state_attributes.day_rank: 0.0`.

5. `tests/closures.json` (auto-merged by `ledger_merge.py`)
   - Merged as sets for `class_ratchet.py` (1296 entries), `entities.py` (1205 entries), `harness_headers.py` (913 entries), and `features_actuation.py` (215 entries).

## Read-back of untouched R13-BLUEPRINTS files

- `git diff --stat ca34e95a6c 5d8efe3135 -- blueprints/ docs/automations.md custom_components/heatpump_optimizer/price_model.py custom_components/heatpump_optimizer/payload.py custom_components/heatpump_optimizer/manual_plan.py` is empty: all five blueprints, `docs/automations.md`, `price_model.py`, `payload.py`, and `manual_plan.py` match `ca34e95a6c` byte-for-byte.
- `git diff af587d87d7 5d8efe3135 -- README.md` changes only the EV and price-peak blueprint summary bullets.
