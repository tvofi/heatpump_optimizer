## Head

Part 1 of `R11-OUTSIDE-WOOD-MASONRY-HEATER` (addresses #4244 by `joonas141`; leaves #4244 open for Part 2 dashboard card and advisor integration) at `fabb4a9ae9e7a556e46f3925221a1e0f98d1a342` merged cleanly with `origin/main` (`2408386612`, `v10.4.9`).

Implements room-side heat sources outside the hydronic loop in pure `custom_components/heatpump_optimizer/room_source.py` with two independent slots (`a`, `b`; stored presets `masonry`, `stove`, `fireplace`, `other-stored`, and instantaneous presets `air-to-air`, `electric-panel`, `other-instant`), two-zone placement (`both`, `upper`, `lower`), restart persistence under `store.py` (`room_source`, hourly + unload), `learning_freeze.Facts` / `Evidence` gating, options UI under `Building` (`Room heat sources`) across `strings.json` and all six translations, `README.md` (`Removal`: 14 `.storage/` files) + `dev/audit/rounds/round4/D6/claims.{json,md}` (`C82`, `C83`, `C125`) + `tests/entities.py` (`_room_source_store` census) updates, and `docs/configuration.md` (`Room heat sources`) + `docs/how-it-works.md` + `docs/architecture.md` updates.

Design verdict `4c09497f` notes resolved:
- Carry 0 (`saving-words`): `docs/configuration.md` (`Room heat sources`) states explicitly that room-source heat is excluded from the thermostat saving baseline, so displayed savings include heat-pump electricity displaced by the room fire or panel rather than optimiser scheduling alone.
- Carry 1 (`d4-quote`): "D4 RULING (orchestrator, 2026-12-13, under mandate 6893738184 after 5 min of owner silence; the owner may override): room-source heat is EXCLUDED from the saving baseline, the same as the wood furnace reference exclusion; the counting variant stays only as the rejected alternative."
- Carry 2 (`replay-signature`): `_replay_step` places `room_heat_kw` after `house_heat_kw` (and `source`), and `_replay_interval` passes identical 9-argument positional calls when no room-source slot is configured or releasing.

## Mutation proof

```text
PROOF custom_components/heatpump_optimizer/room_source.py:66 CONST_SWAP: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_source.py:285 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/boost.py:882 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/boost.py:893 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/valve_store.py:523 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

## Null control

- Unconfigured room sources (`room_source_a_kind` / `b_kind` absent or `none`): `room_source.configured` returns `False`, `interval_kw` and `forecast` return `None`, `freeze_fields` returns `{}`, `boost.restore_room_source` and `persist_room_source` perform zero store I/O, `payload.room_sources` is omitted, `_replay_interval` emits identical 9-arg replay tuples, and `ThermalModel.simulate_step` / `simulate_trajectory_batch` with `room_heat_kw=None` match unpatched execution bit-for-bit.
- Baseline exclusion (D4 ruling): `HeatPumpOptimizer.optimize` leaves `_compute_baseline_power` and `_thermostat_held_state` independent of `room_heat_kw`, matching baseline power schedules and costs identically whether room-source firing is active or absent.

## Architecture score

Architecture score: dS +0.8876 (duplication_copies 10 -> 9, literal_clone_copies 114 -> 111; coordinator_private_reach = 0, unloaded_package_imports = 0).

- `coord_footprint`: rises (`2493 -> 2520`) solely from coordinator integration hooks (`boost._room_source_store`, `boost.persist_room_source`, `boost.restore_room_source`, `room_source.states_for`, `_observe_hybrid_interval`, `_replay_interval`, `_solve_record`, `_build_data_dict`, `_update_external_heat_detection`) while keeping all estimation, forecast bounds, and serialization inside HA-free `room_source.py`.
- `params_over_10`: rises (`6 -> 8`) because verdict `replay-signature` (`4c09497f`) places `room_heat_kw` after `house_heat_kw` on `_replay_step`, and `valve_store.single_valve_rates` appends optional `room_heat_kw: tuple[float, float] | None = None` behind its ten pinned positional arguments (`tests/arch_score_head.py`).

## Unpinned sites

- `custom_components/heatpump_optimizer/boost.py:882 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:890 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:893 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:893 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:894 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:894 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:897 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:616 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:621 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:623 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:1610 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:1641 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3835 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3835 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3852 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/const.py:1606 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8060 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10750 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/learning_freeze.py:144 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/learning_freeze.py:146 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1009 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3372 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3374 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3374 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3375 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3375 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3377 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3378 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3378 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3530 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3532 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3533 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3533 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3582 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3582 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3953 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3956 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3956 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3957 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3958 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5934 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6198 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:61 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:62 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:63 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:64 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:65 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:66 CONST`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:175 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:180 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:186 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:188 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:193 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:197 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:197 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:199 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:203 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:203 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:205 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:209 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:211 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:215 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:237 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:254 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:259 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:264 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:264 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:280 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:285 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:285 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:293 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:294 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:298 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:302 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:303 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:304 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:305 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:307 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:314 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:315 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:315 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:316 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:317 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:318 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:320 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:322 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:324 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:325 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:326 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:326 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:329 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:330 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:332 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:332 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:333 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:334 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:336 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:343 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:345 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:347 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:349 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:350 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:356 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:356 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:358 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:358 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:358 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:360 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:367 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:367 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:368 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:370 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:381 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:382 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:386 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:390 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:392 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:393 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:393 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:394 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:395 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:396 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:397 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:399 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:430 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:432 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:435 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:437 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:447 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:449 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:450 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:455 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:460 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:460 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:462 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:462 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:467 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:476 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:482 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:482 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:485 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:492 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:495 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:495 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:502 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:502 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:502 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:505 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:505 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:509 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:509 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:511 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:511 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:514 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:519 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:519 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:521 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:522 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:526 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:526 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:529 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:529 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:530 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:531 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:533 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:535 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:540 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:540 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:542 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:543 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:545 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:553 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:553 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:557 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:560 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:560 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:564 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:570 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:577 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:583 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:583 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:585 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:593 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:596 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:597 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:602 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:607 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:607 CMP_BOUND*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:607 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:613 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:617 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:620 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:624 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:625 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:640 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:647 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:664 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:3112 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:3114 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4064 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4066 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4107 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4110 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4493 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4494 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4498 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:63 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:67 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:78 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:523 RETURN_DEL`: pinned by `mutation-autofix`

## Figures

- `tests/features.py`: `6489/6489` checks passed (`tests/features_frozen_budgets.json` line budget `106242 == 106242`, `features_freeze.py --check` `0` refusals).
- `tests/features_surface.py`: `696/696` checks passed (7-day fired-mass replay & planning, two-zone valve/batch parity, `#4252` carry, `boost` store guards/throttle, `two_zone_flow_set` mutant killer).
- `tests/features_inputs.py`: `112/112` checks passed (B1-B4 forecast bounds, 12h/60m/cooling guards, D12 matrix, store bounds, freeze matrix).
- `tests/features_model.py`: `196/196` checks passed (replay 9-arg vs 11-arg signature parity, external-heat/wood-furnace independence, pump observe isolation).
- `tests/config_flow_steps.py`: `932/932` checks passed (`reconfigure_round_trips=1`, `options_close_round_trips=1`, `duplicate_aborts=1`).
- `tests/finite_boundary.py`: `137/137` checks passed (`store_version_unsurfaced=0`).
- `tests/guard_pins.py`: `602/602` checks passed.
- `tests/doc_claims.py`: `474/474` checks passed.
- `tests/arch_score_head.py`: `18/18` checks passed.
- `tests/typing_ruler.py`: `9/9` mypy checks and `12/12` source checks passed (`0` errors across 122 source files).
- `tests/wood_advisor.py`: `28/28` checks passed.
- `dev/audit/rounds/round4/D6/claims.py`: `123` true, `0` false, `0` stale, `2` unverifiable (`C109`, `C111`).
- `tests/md_tables.mjs`: `0` swallowed/orphaned/misrendered across `8` doc files.
- `tests/golden.py --only config_flow` (`GOLDEN_MODE=strict`): `1/1` scenario unchanged; `tests/env_drift.py` `--claims-only` (`ok`), `origin/main` (`0` unclaimed drift / `0` stale across `5` sensitive scenarios).
- `tests/structure.py` (`0` breaches on `fabb4a9ae9`; tightened `class_excess_loc 16606 -> 16466`, `max_class_loc 7512 -> 7493`, `module_excess_loc 21579 -> 21468`) and `tests/comment_ratchet.py` (`2262 -> 2262`, OK on `fabb4a9ae9`).

## Red checks

- `mutation`: 210 diff-added candidate sites remain unpinned locally (`tests/mutation_table.py --pin-killed` hit wall-clock budget after null-control baselines); 5 targeted mutants are proved (`PROOF`) above via `tools/audit/seat/mutant_run.py --probe`. Cheaper detector: GitHub Actions `mutation-autofix` (`--pin-killed`, `ci-autofix.md`) pins killed mutants automatically (~1-2 min CI job once the PR opens; no code defect, only unrun pin population). (Local macOS `tests/entities.py` hit `3092/3094` on Darwin host-only differences: Linux `/proc/self` descendant wait in `tools/coverage/coverage_tree.sh` and CPU-contended `py-spy` timing in `tests/nightly_ha.py`.)
- `tests / mutation` at fabb4a9ae9e7: red by construction on the 210 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

- `none`

## Contribution licence

- [x] I agree to the conditions of the [Contribution Licence](CONTRIBUTING.md).

Third-party: none
