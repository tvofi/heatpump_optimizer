## Re-cut

Re-cut body for `R12-OWNER-CIRCULATION-PLANNING` updated for the round-3 `shutdown-ordering` fix (`49367be0` blocked `2ccf35ebc562910986729c342359667401ae7b94` because `off_restore.async_let_go` awaited `_BEFORE_STOP` before setting `held.closing = True` and outside `STOP_WAIT_S`, and `circulation.async_stop` awaited `off_restore.async_landed` before checking `_standing(entry).alone`).

Behind a buffer tank the heating circulation pump stands while the rooms are warm, so heat stays in the tank instead of circulating into rooms already at the top of their comfort band. This is Part 1 of the approved design (`design/r12-owner-circulation-planning` at `07e77e49`, verdict `c44fe6bc`). Part 2 (telling the plan of the stand and ranking two plans) was removed in `64c2335a`. Parts 3 and 4 are carries.

This branch is stacked on batch D (`4a44a6f34277cbe03b5208247b718418bf136c6e`) with `origin/main` (`60032bc8ebd4111caea1bf870c59f3c9be7a737d`) merged cleanly (`git merge-tree --write-tree origin/main HEAD` exits `0`, tree `994537a03f7177ba386f35e5704e2344be87a3bd`).

## Head

430315d20859764198ad6fdb3a10942b1e1a1c5b

(Code and test commit `b292b4210352bf29f9e2ac65a513687ee0121893`; `c1ed98e945d6ff81473642a5d1c8d7849dd14fb7` removes 6 stale `tests/mutation_ledger/killed_by/*.json` pins; `430315d20859764198ad6fdb3a10942b1e1a1c5b` cleanly merges `origin/main` `60032bc8ebd4111caea1bf870c59f3c9be7a737d`, resolving the single test-section conflict in `tests/features_plan.py` with `off_restore.py` and `circulation.py` unchanged on `origin/main`.)

## What changed in this re-cut

- **Fixed `shutdown-ordering` in `off_restore.py` and `circulation.py` (`b292b42103`):**
  - `off_restore.async_let_go` computes `first_stop = reason == "stop" and not held.closing`, sets `held.closing = True`, and initializes/checks `held.let_go_by` (`STOP_WAIT_S`) **before** calling `_run_before_stop`.
  - `_run_before_stop` executes `_BEFORE_STOP` hooks inside `asyncio.timeout_at(min(held.let_go_by, now + STOP_WAIT_S / 2))`, reserving at least half of `STOP_WAIT_S` for `_STOP_RESTORES`. `TimeoutError` and `Exception` are caught and logged via `log_held` so a hung or raising hook never starves `pump_arbiter_supply` restore; a cancelled first shutdown leaves `held.closing = True` so a retry never runs `_BEFORE_STOP` twice.
  - Each running hook receives a single-use stop-time write exemption via `_Held.stopping`, `off_restore.may_stop`, and `off_restore.take_stop` (cleared in `finally` and consumed on first use). `off_restore.async_arm` remains strictly closed once `held.closing = True`, so concurrent `command(SPACE, False)` writes cannot pass.
  - `circulation.async_stop` checks `_standing(entry).alone` **before** `off_restore.async_landed(hass, entry, SPACE)` so a non-stopped pump's hung write cannot stall shutdown, checks `off_restore.may_stop(entry, SPACE)` when `close=False` (`off_restore.may_write` when `close=True`), and passes `_for_stop=not close` into `circulation.command`.
- **Tests and review cleanup (`b292b42103`):**
  - Updated `_ts_lg` assertions in `tests/features_actuation.py` for `closing=True` during `before_stop` and extended `_ts_already_closed` to exercise `close=False` without a stop exemption.
  - Added three failing-first tests in `tests/features_actuation.py`: `_ts_stop_hang` (stage-1 `async_let_go` directly with `inflight_alone_false`, `inflight_alone_true`, `circ_on_hangs`, and `hook_raises`, plus async `switch.hp` yield and `elapsed < 0.05` on `inflight_alone_false`), `_ts_stop_cancel_retry`, and `_ts_stop_concurrent_off` (also verifying single-use `take_stop`).
  - Moved the misplaced `R12-OWNER-CIRCULATION-PLANNING` section header and `learning_freeze` import in `tests/features_model.py` below the four `D3-s1-01` checks.
- **Stale mutation ledger pins (`c1ed98e945`):** removed the 6 stale pin JSON files reported by `tools/pr/ci_predict.py --base origin/main` (`circulation.py:command GUARD_OFF 870d9144` invalidated by the `_for_stop` branch, plus 5 pins from merging `origin/main` `d8f38327b8` in `comfort_floor.py`, `optimizer.py`, and `room_source.py`).
- **Prior merge with `origin/main` (`d8f38327b8`, `2ccf35ebc5`):** resolved all 22 conflicts across `circulation.py`, `off_restore.py`, `tests/features_actuation.py`, `circulation.py/@module.GUARD_OFF.e1433e05.json`, and stacked batch D conflicts; restored `comfort_floor.raised_floor`'s 3-tuple return and `_Horizon` / `SolveLimits` floor fields; removed obsolete `ZoneActuationSlot` check; aligned `_mf_arms.through`; simplified `played()` in `optimizer.py` so `_optimize_with_dhw` dropped from `cc=17` to `cc=13`. `away.py` carries `origin/main`'s incoming 9-line edit (`+1/-8`: `HeatPumpOptimizerConfigEntry` type annotation on `watch_away_inputs` and deletion of unused `floor_drop_c`).
- **Protected files:** `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `origin/main` (`d8f38327b8`).

## What a user sees change

- In a house with a mixing valve, a buffer tank of 100 L or more whose volume is entered, a heating pump entity, no combi store, no zone groups, and no wood tank outside the plan's model: the pump stops when a room reaches the top of the comfort band while every room is over the day's highest target, and runs again when any room is back at that target.
- It runs at once when freezing outside, when a room is within 0.3 °C of its floor, when a tank heated by a fire or outside source is over its maximum less 3 °C (67 °C by default), when a required reading is lost, and under boost, comfort mode, a fault hold, or a heating second source.
- A 24 h stand is broken by a 10 min run so the pump does not seize.
- When Home Assistant stops, a pump held only by this stop is told to run inside the shutdown job after `off_restore` closes arming (bounded to at most half of `STOP_WAIT_S` so the heat pump power switch always retains time to restore) and before the stop event disconnects integrations; it stays armed for the next start. If today's rule stopped the pump, it is left off while `off_restore` still closes immediately and restores any `stop=True` switch.

## Mutation proof

### Round 3 `shutdown-ordering` fix (`b292b42103`)

Failing-first tests added to `tests/features_actuation.py` and run on `2ccf35ebc5` before editing `off_restore.py` or `circulation.py`:

- Full `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` (first draft): `3 of 657 FEATURE CHECKS (ACTUATION SEAM) FAILED`.
- Isolated circulation runner (`run_circ_sec.py`, after tightening `_ts_stop_concurrent_off` to pop the cached commanded entry and gate `turn_off` behind `turn_on`): `3 of 34 CIRC FAILED`:
  - `inflight_alone_false`: `('TIMED_OUT', 'off', False, ['circulation_space', 'pump_arbiter_supply'])`
  - `inflight_alone_true`: `('TIMED_OUT', 'off', False, ['circulation_space', 'pump_arbiter_supply'])`
  - `circ_on_hangs`: `('TIMED_OUT', 'off', False, ['circulation_space', 'pump_arbiter_supply'])`
  - `hook_raises`: `RuntimeError('hook failed')`
  - cancel/retry: `((False, 'off', 1), (True, 'on', 2, ['circulation_space']))`
  - concurrent `turn_off`: `([('switch.circ', 'turn_on', False), ('switch.circ', 'turn_off', True)], 'off', True, ['missing'])`

After the fix (`b292b42103`), `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` passed `ALL 657 FEATURE CHECKS (ACTUATION SEAM) PASSED` and the isolated runner passed `ALL 34 CIRC PASSED`.

First `mutant_run.py` pass (at `d85951658f`, when `_ts_stop_hang` called `ha_stop_event` which swallows stage-1 exceptions and runs stage 2) caught 4 survivors (`async_let_go_before_by_full_wait`, `run_before_stop_drop_timeout_catch`, `run_before_stop_drop_exception_catch`, `async_stop_alone_after_landed`). After updating `_ts_stop_hang` in `b292b42103` to call stage-1 `off_restore.async_let_go` directly with an async yield on `switch.hp` `turn_on` and `elapsed < 0.05` on `inflight_alone_false`:

`python3 tools/audit/seat/mutant_run.py --in-place --timeout 30 --spec <scratch>/mutants_r3.json --cmd "env PYTHONPATH=tests:tests/hastub python3 <scratch>/run_circ_sec.py"`:

- `SURVIVED NULL`
- `KILLED async_let_go_closing_after_before_stop`
- `KILLED async_let_go_drop_closing_check_in_first_stop`
- `KILLED async_let_go_drop_reason_stop_guard`
- `KILLED async_let_go_before_by_full_wait`
- `KILLED run_before_stop_drop_timeout_catch`
- `KILLED run_before_stop_drop_exception_catch`
- `KILLED take_stop_drop_discard`
- `KILLED async_stop_alone_after_landed`
- `KILLED async_stop_drop_may_stop`
- `KILLED async_stop_for_stop_false`
- `KILLED command_ignore_take_stop`

### Prior delta against `b9759189` (correction)

The wood-tank clause `and (params.two_tank_modelled or not params.wood_tank_configured)` was already present in `b9759189`. `b9759189..64c2335a` deleted Part 2 (`PlannedStop`, `space_flow`, `pump_stands`, `free_pins`, `abandon_forced_off`), renamed `_stand_of` -> `_standing` and `_flow_since` -> `_flow`, and inlined `begun`. The wood-tank clause remains killed 3/3 (verified by review `b226d45d`: `drop_wood_clause`, `only_not_wood`, `only_two_tank_modelled`).

## Null control

- **Shutdown ordering:** when today's own rule stopped the pump (`alone=False`), `off_restore.async_let_go` leaves `switch.circ` off (`[('turn_off', False)]`), skips `async_landed` (returns in `< 0.05 s` even with a stuck `writing[SPACE]`), sets `closing=True`, and restores `pump_arbiter_supply` (`['turn_off', 'turn_on']`). On `reason="remove"`, `_BEFORE_STOP` does not run (`[('turn_off', False)]`). Verified in `tests/features_actuation.py` (`657/657`).
- **Tank stop harness (prior sweep on `64c2335a`):** today's play on a price perturbed by 1e-6 (7 pairs: at most `+8.0` on `958`, up to `0.25 h` missed hot water movement), establishing the harness noise floor.
- **Unmodified configurations:** installs with no pump entity, no throttling valve, unentered volume, tank under 100 L, combi store, zone groups, or unmodelled wood tank follow today's rule and emit nothing to the learners (`tests/features_actuation.py`).

## Unpinned sites

`python3 tools/pr/ci_predict.py --base origin/main` (at `b292b42103`, against `d8f38327b872`) reports **407** unpinned site(s): **12** in `off_restore.py` / `circulation.py` (covered by `tests/features_actuation.py` and `mutant_run.py`, pinned by `mutation-autofix` after push) and **395** from stacked batch D (`4a44a6f3`). `if TYPE_CHECKING:` in `circulation.py` is triaged in `tests/mutation_ledger/survivor_triage/circulation.py/@module.GUARD_OFF.e1433e05.json` citing `tests/typing_ruler.py`.

<details><summary>Unpinned sites against origin/main (407)</summary>

- custom_components/heatpump_optimizer/away.py:397 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:400 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:433 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:441 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:444 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:73 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:73 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:74 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:75 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:76 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:76 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/circulation.py:116 GUARD_OFF: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/circulation.py:117 GUARD_OFF: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/circulation.py:119 GUARD_OFF: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/circulation.py:235 GUARD_OFF: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/circulation.py:239 GUARD_OFF: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/comfort_floor.py:15 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/comfort_floor.py:46 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/comfort_floor.py:47 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:979 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:979 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:2436 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:4606 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:4606 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6660 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:7672 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:7672 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:43 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:48 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:361 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:363 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:373 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:374 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:377 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:378 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:381 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:392 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:396 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:396 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:413 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:416 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:424 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:424 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:426 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:436 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:437 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:439 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:440 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:447 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:447 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_planner.py:714 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:192 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:211 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:289 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:289 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:300 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:324 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:326 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:326 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:327 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:329 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:329 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:342 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:357 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:357 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/entry_config.py:186 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/entry_config.py:187 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/entry_config.py:475 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fd_gradient.py:37 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1513 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1515 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/ledger.py:92 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:32 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:57 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:71 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:83 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:86 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:107 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:123 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:125 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:143 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:162 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:162 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:164 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:176 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:178 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:180 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:193 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:193 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:196 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:199 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:208 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:213 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:213 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/manual_plan.py:299 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/manual_plan.py:299 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:223 GUARD_OFF: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/off_restore.py:380 RETURN_DEL: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/off_restore.py:385 GUARD_OFF: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/off_restore.py:388 RETURN_DEL: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/off_restore.py:796 BOOLOP: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/off_restore.py:803 GUARD_OFF: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/off_restore.py:804 CLAMP_DROP: pinned by `mutation-autofix` (covered by `tests/features_actuation.py` / `mutant_run.py`)
- custom_components/heatpump_optimizer/optimizer.py:312 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:314 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:397 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:405 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:411 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:413 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:414 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:899 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:908 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:994 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:996 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:996 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:996 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:999 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1072 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1095 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1108 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1109 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1109 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1109 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1112 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1119 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1121 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1122 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1126 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1139 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1139 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1303 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1305 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1336 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1353 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1355 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1365 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1435 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1741 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1748 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1764 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1772 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1835 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1842 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1905 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1956 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1966 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1967 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1969 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1986 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1986 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1986 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2050 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2050 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2050 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2054 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2061 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2065 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2067 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2078 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2171 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2181 CMP_BOUND*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2188 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2190 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2193 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2196 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2197 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2208 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2212 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2897 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2908 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3421 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3421 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3421 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3422 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3583 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3586 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3637 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3673 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3681 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3682 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3694 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3694 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3696 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3711 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3715 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3856 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3856 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3858 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3865 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:4132 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:4181 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5023 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5025 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5044 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5054 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5128 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5193 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5268 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5268 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5305 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5318 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5384 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5508 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5510 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5512 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5604 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5609 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5781 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5781 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5887 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5888 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5890 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5894 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5897 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5921 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6198 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6202 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6209 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6209 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6211 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6213 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6346 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6435 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6439 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6441 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/price_tiles.py:239 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:176 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:191 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:195 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:195 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:207 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:115 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:117 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:120 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:122 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:154 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:154 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:359 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:361 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:362 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:368 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:368 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:370 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:379 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:380 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:580 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:610 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:619 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:620 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:339 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:341 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:366 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:404 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:408 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:410 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:420 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:422 CLAMP_DROP*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:423 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/slot_drivers.py:113 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/slot_drivers.py:116 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/slot_drivers.py:118 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/slot_drivers.py:119 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/slot_drivers.py:119 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/slot_drivers.py:123 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:779 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:785 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:861 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:867 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:916 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:921 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:923 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:928 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:695 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:697 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:698 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:698 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:704 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:705 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:705 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:956 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:956 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:959 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:959 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:1938 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2187 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2187 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2187 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2209 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2210 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2293 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2293 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2335 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2342 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2354 CMP_BOUND*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2354 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2356 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2357 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2362 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2362 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:213 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:215 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:517 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:519 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:521 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:538 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:544 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:548 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:550 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:551 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:557 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:1300 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:1313 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:1316 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:1322 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:33 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:59 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:83 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:83 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:90 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:91 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:92 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:93 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:94 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:121 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:125 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:127 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:128 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:132 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:133 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:134 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:134 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:137 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:139 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:141 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:150 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:152 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:155 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:161 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:164 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:165 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:169 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:170 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:182 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:187 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:191 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:196 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:202 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:211 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:220 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:220 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:226 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:239 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:239 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:240 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:241 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:242 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:276 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:302 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:304 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:306 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:312 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:317 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:325 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:359 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:374 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:374 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:378 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:382 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:387 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:392 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:394 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:414 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:418 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:419 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:420 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:421 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:434 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:455 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:458 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:460 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:461 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:486 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:500 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:503 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:515 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:519 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:520 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:525 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:528 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:540 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:549 RETURN_DEL: batch D's, dispositioned there

</details>

## Figures

- `git merge-tree --write-tree origin/main HEAD`: exit `0`, tree `994537a03f7177ba386f35e5704e2344be87a3bd` (against `origin/main` `60032bc8ebd4`)
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-circulation-planning --commits HEAD --over refs/remotes/origin/main`: exit `0` (`PRIVACY_OK`)
- `python3 tests/structure.py`: exit `0`, `STRUCTURE RATCHET PASSED` (`class_excess_loc=15246`, `max_class_loc=6598`, `module_excess_loc=19632`, `methods_over_150=10`, `functions_cc_over_15=24`, zero budget raises vs `origin/main`)
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: exit `0`, `claims hygiene: origin/main ok`
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: `ALL 657 FEATURE CHECKS (ACTUATION SEAM) PASSED` (at `b292b42103`)
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 99 FEATURE CHECKS (CYCLE SEAM) PASSED` (at `b292b42103`)
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/features_model.py`: `ALL 719 FEATURE CHECKS (MODEL SEAM) PASSED` (at `b292b42103`, section header moved below `D3-s1-01`)
- `python3 tools/audit/seat/mutant_run.py --in-place --timeout 30 --spec <scratch>/mutants_r3.json --cmd "env PYTHONPATH=tests:tests/hastub python3 <scratch>/run_circ_sec.py"`: `SURVIVED NULL`, 11/11 `KILLED` (at `b292b42103`)
- `tests/structure_budgets.json` trajectory:
  - `class_excess_loc`: `15445` (batch D `4a44a6f3`) -> `15426` (`b9759189`) -> `15435` (`64c2335a`) -> `15246` (`2ccf35ebc5`, `b292b42103`, `c1ed98e945`, `-154` vs `origin/main` `d8f38327b8` `15400`)
  - `max_class_loc`: `6817` (`4a44a6f3`) -> `6795` (`b9759189`, `64c2335a`) -> `6598` (`2ccf35ebc5`, `b292b42103`, `c1ed98e945`, `-28` vs `origin/main` `6626`)
  - `module_excess_loc`: `19974` (`4a44a6f3`) -> `19964` (`b9759189`, `64c2335a`) -> `19632` (`2ccf35ebc5`, `b292b42103`, `c1ed98e945`, `-88` vs `origin/main` `19720`)
  - `methods_over_150`: `11` (`d8f38327b8`, `64c2335a`) -> `10` (`2ccf35ebc5`, `b292b42103`, `c1ed98e945`, `-1`)
  - `functions_cc_over_15`: `24` (unchanged)
- **Prior `64c2335a` closed-loop sweep** (not re-run after merge; `pump_schedule.py`, `rooms.py`, and `r12_circulation_tank_stop.py` are unchanged from `64c2335a`; `away.py` carries `origin/main`'s incoming 9-line edit — `+1/-8` type annotation on `watch_away_inputs` and deletion of unused `floor_drop_c`):
  - `install 969` (plant 16, 2 h, 65 °C, 4-way, `real_em=False` plan emitters, verified by review `b226d45d`): `5205.649 -> 3237.114` (`-1968.535`), `hard=[]`
  - `install 489 --fire` (plant 16, 30 min, 24 h, 50 °C, 3-way, `real_em=True`, verified by review `b226d45d`): `5.3796 -> 5.3796` (`0.000`), `still=0.0`
  - `python3 dev/audit/harnesses/r12_circulation_tank_stop.py settings`: `RESULT keys 134 read 99 never 35`
  - **Harness notes (`dev/audit/harnesses/r12_circulation_tank_stop.py`):**
    1. DHW draw is hardcoded (`2.2` kW at `06:00–08:30` and `17:00–19:00`) regardless of `dhw_daily_consumption` and `dhw_windows`, though `settings` counts both as read because `ThermalParameters.from_config` parses them.
    2. Short-circuits `stopper.holds(...)` when `space_pump_should_run` is `False`, whereas `circulation.async_drive_space` calls `tank_stop` every cycle. Neither changes the direction of the `today` vs `stop` comparison.

## Architecture score

Measured against `origin/main` (`d8f38327b872`) three-dot by `tools/audit/archscore/score.py` (invoked by `prepr.sh --body-check` / `budget_raise_gate.py` at `c1ed98e945`): `Architecture score: dS +3.7106 WORSENS` (includes stacked batch D `4a44a6f3`). Structural budget metrics are unchanged from `2ccf35ebc5`:

- `class_excess_loc`: `15246` (`-154` vs `origin/main` `d8f38327b8` `15400`).
- `max_class_loc`: `6598` (`-28` vs `origin/main` `6626`).
- `module_excess_loc`: `19632` (`-88` vs `origin/main` `19720`).
- `methods_over_150`: `10` (`-1`).
- Prior batch-D-to-branch delta (at `ece754ae`): `Architecture score: dS +0.0035`, `coord_footprint 2469 -> 2463`.

## Raise justification

This change raises no cap. Against `origin/main` (`d8f38327b8`), `tests/features_frozen_budgets.json` rises (`lines: 105525 -> 106093`), inherited from stacked batch D (`4a44a6f3`).

- `tests/structure_budgets.json` matches measured values (`class_excess_loc: 15246`, `max_class_loc: 6598`, `module_excess_loc: 19632`, `methods_over_150: 10`), strictly below both parents (`origin/main` `d8f38327b8` and `64c2335a`).

Payments tried: none here, since this branch raises no cap of its own; batch D (`4a44a6f3`) owns the `tests/features_frozen_budgets.json` raise (`lines: 105525 -> 106093`).

Measured at `c1ed98e945` three-dot against `origin/main` (`d8f38327b872`) by `tools/audit/archscore/score.py` (via `budget_raise_gate.py` in `prepr.sh --body-check`; includes stacked batch D `4a44a6f3`, which owns the `tests/features_frozen_budgets.json` raise):

Architecture score: dS +3.7106 WORSENS

## Red checks
- `governance / wave-script` (historical commit in branch lineage): cheaper detector is `node tools/policy/agreement.mjs --only discovery` (~60s local; passes at head `430315d20859`).
- `tests / briefs` (historical commit in branch lineage): cheaper detector is `node tools/policy/brief_lint.mjs` (~2s local; passes at head `430315d20859`).

- `budget-raise-gate`: red on `tests/features_frozen_budgets.json: lines: 105525 -> 106093`, inherited from stacked batch D (`4a44a6f3`); this branch raises no cap of its own (`tests/structure_budgets.json` strictly drops vs both parents). No cheaper detector gap: `prepr.sh --body-check` already detects the raise directly from the `origin/main` diff at zero standing cost.
- `tests/features_surface.py` (`R12-OUTSIDE-REPORT-LEARN-WHY`): **pre-existing cross-batch interaction** between stacked batch D (`4a44a6f3`, `R12-SEAM-solver-tank-credit` / `nzone_active`) and `origin/main` (`d8f38327b8`, `R12-OUTSIDE-REPORT-LEARN-WHY`).
- `tests/arch_score_head.py` / `hub_solve_writes`: not re-run (prior measurement showed `hub_solve_writes` exceeds 5 GB on batch D's tree).
- Not run in this seat: full `tests/env_drift.py` capture (`--claims-only origin/main` passed), `tests/golden.py`, `tests/entities.py`, `tests/typing_ruler.py`, `tests/mutation_table.py`, `tests/stress.py`, `card_browser.mjs` (no card changes), `tests/features_plan.py`, `tests/config_flow_steps.py` (previously `1292` passed at `2ccf35ebc5`), full `r12_circulation_tank_stop.py` 185-row sweep.
- Scoped `prepr.sh` was not run because the stacked batch D base already carries `hub_solve_writes` OOM and the 395 batch D unpinned sites.
- `tests / mutation` at c1ed98e945d6: red by construction on the 407 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- Part 3 (4-way valve law) and Part 4 (bill rise in combi stores). Carry: dismissed: meant for `R12-OWNER-CIRCULATION-PLANNING` on the round 12 roster.
- Zone groups receive the tank stop once `away.delivered_band` answers per group. Carry: dismissed: meant for `R12-NZONE-CYCLE-SURFACE` on the round 12 roster.
- `R12-OUTSIDE-REPORT-LEARN-WHY` compatibility with batch D (`R12-SEAM-solver-tank-credit` shifting `_WHY_DEAR` start from step 0 to step 20, and `slot_drivers.zone_scores` support for `nzone_active`). Carry: dismissed: meant for batch D merge reconciliation with `origin/main` `d8f38327b8`.
- `tools/audit/archscore/metrics/hub_solve_writes.py` memory growth on batch D's tree. Carry: dismissed: meant for batch D on the round 12 roster.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
