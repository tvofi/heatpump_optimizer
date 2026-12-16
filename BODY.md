## Head

`5ec891bdeba1f6be4911a84e456cc00e8fc415ce` is the head measured (`origin/main` `b07ba1e0a4`, 2026-12-16T08:33Z). It starts from `2056a098b3960bf7518f1147eb92400b57b5b85f` (PR head `8d09215b4e` + `origin/handoff/r11-outside-wood-masonry-heater` `63334a5d6b` + `origin/main` `11757d90ea`, merged by `update_pr.sh`; clean against `origin/main` `b07ba1e0a4`: `git merge-tree --write-tree origin/main HEAD` rc 0) and adds:

- `thermal_model.py`: the per-step `_step_room_heat` helper is deleted and the room-side heat is the inline per-step conditional the neighbouring `humidity` / `valve_target` arguments use, in `simulate_trajectory`, `simulate_trajectory_batch` and `simulate_with_dhw`. The helper was one production call per trajectory step on every install, configured or not; that is the `tests / fast (3.14)` stress red (`heavy_old/winter` 1.056x, `thermal_model.py +82374`). `module_excess_loc` 21457 -> 21451 recorded.
- `tests/features_surface.py`: a value check that each of the three trajectory paths hands the room-heat columns to its step in order (upper-only heat warms the upper floor more than lower-only heat, and the reverse). The upper/lower column swap survived every room-source check before it: the scalar/batch parity check reads both sides through the same mutant.
- Owed red 2 (`instrument-self-tests`, `d1-inputs`) is green at this head without a change here: `python3 tools/audit/enumerate.py --self-test` prints `SELF-TEST passed (167 arms)` (4eeccca529's repair, carried in by the merge).

Part 1 of `R11-OUTSIDE-WOOD-MASONRY-HEATER` (addresses #4244 by `joonas141`; leaves #4244 open for Part 2 dashboard card and advisor integration) implements room-side heat sources outside the hydronic loop in pure `custom_components/heatpump_optimizer/room_source.py` with two independent slots (`a`, `b`; stored presets `masonry`, `stove`, `fireplace`, `other-stored`, and instantaneous presets `air-to-air`, `electric-panel`, `other-instant`), two-zone placement (`both`, `upper`, `lower`), restart persistence under `store.py` (`room_source`, hourly + unload), `learning_freeze.Facts` / `Evidence` gating, options UI under `Building` (`Room heat sources`) across `strings.json` and all six translations, `README.md` (`Removal`: 14 `.storage/` files) + `dev/audit/rounds/round4/D6/claims.{json,md}` (`C82`, `C83`, `C125`) + `tests/entities.py` (`_room_source_store` census) updates, and `docs/configuration.md` (`Room heat sources`) + `docs/how-it-works.md` + `docs/architecture.md` updates.

Design verdict `4c09497f` notes resolved:
- Carry 0 (`saving-words`): `docs/configuration.md` (`Room heat sources`) states explicitly that room-source heat is excluded from the thermostat saving baseline, so displayed savings include heat-pump electricity displaced by the room fire or panel rather than optimiser scheduling alone.
- Carry 1 (`d4-quote`): "D4 RULING (orchestrator, 2026-12-13, under mandate 6893738184 after 5 min of owner silence; the owner may override): room-source heat is EXCLUDED from the saving baseline, the same as the wood furnace reference exclusion; the counting variant stays only as the rejected alternative."
- Carry 2 (`replay-signature`): `_replay_step` places `room_heat_kw` after `house_heat_kw` (and `source`), and `_replay_interval` passes identical 9-argument positional calls when no room-source slot is configured or releasing.

## Mutation proof

```text
PROOF custom_components/heatpump_optimizer/room_source.py:66 CONST_SWAP: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_source.py:283 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/boost.py:882 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/boost.py:893 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/valve_store.py:523 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

Hand mutant (added lines, not drawn by `--list` as `LINE_REVERT`): `thermal_model.py` `(float(room_kw[i, 0]), float(room_kw[i, 1]))` -> `(float(room_kw[i, 1]), float(room_kw[i, 0]))` at all three trajectory sites, in a detached worktree of `a1dab4147d`. On the mutant `tests/features_model.py` printed `ALL 218 ... PASSED`, `tests/features_inputs.py` `ALL 126 ... PASSED` and `tests/features_surface.py` (before the new check) `ALL 696 ... PASSED`: it survived. With the new check: mutant `1 of 697 FEATURE CHECKS (surface) FAILED` (`FAIL every trajectory path warms the floor its room-heat column names`), head `ALL 697 FEATURE CHECKS (surface) PASSED`.

## Null control

- Unconfigured room sources (`room_source_a_kind` / `b_kind` absent or `none`): `room_source.configured` returns `False`, `interval_kw` and `forecast` return `None`, `freeze_fields` returns `{}`, `boost.restore_room_source` and `persist_room_source` perform zero store I/O, `payload.room_sources` is omitted, `_replay_interval` emits identical 9-arg replay tuples, and `ThermalModel.simulate_step` / `simulate_trajectory_batch` with `room_heat_kw=None` match unpatched execution bit-for-bit.
- Baseline exclusion (D4 ruling): `HeatPumpOptimizer.optimize` leaves `_compute_baseline_power` and `_thermostat_held_state` independent of `room_heat_kw`, matching baseline power schedules and costs identically whether room-source firing is active or absent.

## Architecture score

Architecture score: dS +0.8875 WORSENS (inadmissible: coord_footprint 2485->2512; params_over_10 6->8; duplication_copies 10 -> 9 +1.2276, literal_clone_copies 114 -> 111 +0.0381, coord_footprint 2485 -> 2512 -0.0156, params_over_10 6 -> 8 -0.3626; coordinator_private_reach = 0, unloaded_package_imports = 0).

- `coord_footprint`: rises (`2485 -> 2512`) solely from coordinator integration hooks (`boost._room_source_store`, `boost.persist_room_source`, `boost.restore_room_source`, `room_source.states_for`, `_observe_hybrid_interval`, `_replay_interval`, `_solve_record`, `_build_data_dict`, `_update_external_heat_detection`) while keeping all estimation, forecast bounds, and serialization inside HA-free `room_source.py`.
- `params_over_10`: rises (`6 -> 8`) because verdict `replay-signature` (`4c09497f`) places `room_heat_kw` after `house_heat_kw` on `_replay_step`, and `valve_store.single_valve_rates` appends optional `room_heat_kw: tuple[float, float] | None = None` behind its ten pinned positional arguments (`tests/arch_score_head.py`).

## Unpinned sites

The 177 keys `tools/pr/ci_predict.py --base origin/main` prints as `PREDICT tests / mutation ADDED UNPINNED` at `5ec891bdeb` (prepr step 6d's rule); each is left to `mutation-autofix`'s pin.

- `custom_components/heatpump_optimizer/boost.py:882 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:890 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:893 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:893 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:894 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:894 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:1598 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3815 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3815 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:604 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:609 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:611 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8061 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/learning_freeze.py:144 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1009 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3362 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3364 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3365 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3365 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3368 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3368 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3520 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3522 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3572 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3943 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3951 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3951 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3952 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5929 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6193 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:180 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:186 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:193 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:197 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:199 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:203 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:203 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:205 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:235 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:257 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:262 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:262 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:278 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:283 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:283 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:292 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:296 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:300 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:301 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:302 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:303 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:305 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:312 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:313 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:314 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:315 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:316 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:318 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:320 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:323 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:326 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:327 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:332 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:339 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:341 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:343 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:346 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:352 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:352 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:354 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:354 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:354 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:356 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:363 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:363 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:364 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:366 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:377 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:378 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:382 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:386 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:388 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:389 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:389 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:390 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:391 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:392 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:393 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:395 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:426 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:428 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:431 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:433 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:443 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:445 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:446 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:451 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:456 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:456 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:458 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:458 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:463 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:472 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:478 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:478 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:481 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:488 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:491 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:491 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:498 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:498 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:498 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:501 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:501 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:505 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:505 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:507 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:507 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:510 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:515 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:515 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:517 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:518 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:522 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:522 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:525 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:525 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:526 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:527 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:529 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:531 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:536 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:536 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:538 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:539 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:541 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:549 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:549 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:553 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:556 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:556 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:560 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:566 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:573 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:579 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:579 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:581 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:589 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:592 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:593 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:598 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:603 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:603 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:603 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:609 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:613 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:616 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:62 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:620 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:621 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:636 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:64 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:643 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:65 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:66 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:660 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4060 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4062 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4103 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4106 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4500 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4501 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4505 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:523 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:63 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:67 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:78 GUARD_OFF`: pinned by `mutation-autofix`

## Figures

- `node tests/card.mjs`: `1745` checks passed (`ALL CARD CHECKS PASSED`), including all `UX-HEALTH A` checks across `en`, `sv`, `de`, `fi`, `nb`, `da`.
- `node tests/card_drift.mjs`: `identical in all 50 states` (`origin/main = f537f5b739fc`, `tree = 7b4a3a4066c2`).
- `tests/features_surface.py`: `696/696` checks passed.
- `tests/features_inputs.py`: `115/115` checks passed.
- `tests/features_model.py`: `218/218` checks passed.
- `tests/config_flow_steps.py`: `935/935` checks passed (`flow_error_triples=69`, `unrecovered_flow_error_triples=0`, `flow_checks_covered=718/718`, `options_steps_covered=25/25`, `reauth_round_trips=1`, `reconfigure_round_trips=1`, `options_close_round_trips=1`, `duplicate_aborts=1`).
- `tests/finite_boundary.py`: `137/137` checks passed (`store_version_unsurfaced=0`, `publish_*_leaks=0`).
- `tests/guard_pins.py`: `602/602` checks passed.
- `tests/arch_score_head.py`: `18/18` checks passed.
- `tests/typing_ruler.py`: `9/9` mypy checks and `12/12` source checks passed (`mypy 2.4.1`, `homeassistant-stubs 2026.9.3`, `0` errors).
- `tests/wood_advisor.py`: `28/28` checks passed.
- `dev/audit/rounds/round4/D6/claims.py --check`: `123` true, `0` false, `0` stale, `2` unverifiable (`C109`, `C111`); `arch_modules_on_disk=122`, `arch_map_listed=122`, `ha_module_level_importers=42`.
- `node tests/md_tables.mjs`: `0` swallowed/orphaned/misrendered across `8` doc files (`self_test_fires=true`).
- `tools/ci/selftest_scope.py`: `static` (`133` gated steps, `0` problems); `select --base f537f5b739fc` (`MODE: SCOPED -- 82 step(s) run`).
- `tests/golden.py --only config_flow` (`GOLDEN_MODE=strict`): `1/1` scenario unchanged; `tests/env_drift.py --claims-only`: `ok`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`84` counting rules, `class_excess_loc=16468`, `max_class_loc=7480`, `module_excess_loc=21475`, `dead_methods=0`, `dead_top_level_symbols=0`); `tools/policy/budget_raise_gate.py`: `RESULT budget_raises=0 count` (`PASS: no budget raise; no owner review is owed`); `tests/comment_ratchet.py`: `OK` (`2261 -> 2261` across `230` files).
- `tools/pr/ci_predict.py --base origin/main`: exit `0` (`201` diff-added unpinned lines / `208` unpinned sites out of `681` total unpinned <= `779` `max_unpinned_sites`; no closures, fast, governance, or instrument red predicted against `f537f5b739fc`).
- `PYTHONPATH=tests/hastub python3 tests/stress.py` with the per-trajectory-list form of the repair (03c0a7199): `ok no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)`. Null control: CI's `tests / fast (3.14)` at `8d09215b4e`, with the per-step helper, read `FAIL ... heavy_old/winter: 1566469 production calls against the baseline's 1484087 = 1.056x ... (thermal_model.py +82374, optimizer.py +8)`. The head's inline form makes no call per step either. The same local run printed `1 of 123 STRESS CHECKS FAILED` on `FAIL its report costs less than one reference solve [report 62.1 ms vs reference solve 29.3 ms]`, a wall-time arm measured while `tests/mutation_table.py --pin-killed` ran on the same host; CI's read at `8d09215b4e` did not name it.
- `python3 tests/structure.py`: passes after `--record` (`module_excess_loc` 21457 -> 21451, BETTER).
- `python3 tools/audit/archscore/score.py --diff origin/main` at `5ec891bdeb`: `duplication_copies 10 -> 9 +1.2276`, `coord_footprint 2485 -> 2512 -0.0156`, `params_over_10 6 -> 8 -0.3626`, `literal_clone_copies 114 -> 111 +0.0381`.
- `PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh` at `5ec891bdeb`: `ci predict` `no closures, fast, governance or instrument red predicted against 11757d90eaa3`; `merged structure` `STRUCTURE RATCHET PASSED`.

## Red checks

Owed reds (`python3 tools/audit/seat/merge_train.py owed-reds`) read at `8d09215b4e`:

- `tests / mutation`: the diff's added unpinned sites, each under `## Unpinned sites` with its disposition; `mutation-autofix` pins the killed ones after the push. Caused by this PR.
- `governance / instrument-self-tests` (`d1-inputs`): caused by this PR, repaired by 4eeccca529; green here (`SELF-TEST passed (167 arms)`).
- `tests / fast (3.14)` (`tests/stress.py` production calls): caused by this PR's per-step `_step_room_heat` call on every install; repaired in `## Head`. Cheaper detector: none; `stress.py`'s production-call channel is the detector and runs in the scoped gate when `thermal_model.py` changes.
- `pr-contract / pr-contract`: code-scanning alert 78 (`py/redos`, `tools/audit/seat/seat_gen.py:36`) is open on `refs/heads/main`, main's own, not this diff's.
- `gate`: the aggregate of the above.

## Forward-carry

none

## Friction

- fixer.md: cost: the brief's `tests/mutation_table.py --pin-killed --base origin/main` ran 72 minutes on this host and was still baselining its 32 drivers (`tests/features.py` alone 1368 s) with 186 sites to drive; it was stopped by PID and pinned nothing, so the sites go to `mutation-autofix`. Carry: dismissed: the CI lane is the documented pinning route (ci-autofix.md).
- gate-scoping.md: cost: prepr ran with `PREPR_SKIP_CLOSURES=1` (owner ruling, triage s6-batch194 P616). Carry: dismissed: closures-autofix covers the pull request.

## Contribution licence

- [x] I agree to the conditions of the [Contribution Licence](CONTRIBUTING.md).

Third-party: none

