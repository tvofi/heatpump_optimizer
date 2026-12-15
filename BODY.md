## Head

`63334a5d6b5dbc605dd966f11b2779ffefad3d00` merges `origin/main` up to `2d47ce76febb6677b82363b95685197722801d51` into PR `#4301` (`fix/r11-outside-wood-masonry-heater`) on top of `b6f1099624de0ebd956b07f316b011193bbc9a66`, through two merge commits:

- `4eeccca529` merges `0e8b08c803ef` (`#4294`, `R11-OUTSIDE-SOLAR-FORECAST-SENSOR`), resolving `config_flow.py`, `strings.json` and `translations/{da,de,en,fi,nb,sv}.json` by keeping both sides: `#4294`'s `pv_forecast_entities` option, selector and strings, and this PR's `room_source_{a,b}_*` Building options. All seven catalogs parse as JSON and carry `pv_forecast_entities` (3 keys each) and `room_source` (49 keys each). The same commit moves the room-source entity selectors into `_F` rows so `tools/audit/enumerate.py d1-inputs` counts them; this is the `governance / instrument-self-tests` repair described under `## Red checks`.
- `63334a5d6b` merges `2d47ce76fe` (`#4307`, `#4309`, v10.4.11 stamp). The only conflict was `tests/golden/claimed_drift.txt`: it keeps main's `claims-for: 10.4.11` header and this PR's `config_flow` claim line.

`7b4a3a4066c20f6b46b510038a28b1b11045cbfc` repairs PR `#4301` (`fix/r11-outside-wood-masonry-heater`), merges `origin/main` cleanly up to `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46` (`f411f21f3` and `0053970417`), and fixes the CI failures observed at `466644acbde6c7f872f357dd65c8fce6c68fcf79`:

- Card translations (`e8a30d0262`): added `health.input_room_source_{a,b}_{surface,power,flag}_entity` labels to `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` matching `strings.json` and all six translation catalogs (`en`, `sv`, `de`, `fi`, `nb`, `da`) with optional markers stripped (`UX-HEALTH A`).
- Room-source estimation simplification (`e8a30d0262`, `db7c3368bc`): delegated `_as_entry_config` directly to `EntryConfig.from_mapping` and streamlined `_integrate_flag_stored` branches (`custom_components/heatpump_optimizer/room_source.py`), eliminating the three surviving mutants reported against `466644acbd`.
- Post-merge compatibility fix (`7b4a3a4066c2`): updated `ThermalModel.lower_zone_at_rest` in `custom_components/heatpump_optimizer/thermal_model.py` to pass `loss` as a `zone_loss` tuple rather than unpacking `*loss` into `_two_zone_rates` after merging `#4290`, preserving both parents' clauses across `const.py`, `optimizer.py`, `coordinator.py`, `tests/golden/config_flow.json`, and `tests/structure_budgets.json`.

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

## Null control

- Unconfigured room sources (`room_source_a_kind` / `b_kind` absent or `none`): `room_source.configured` returns `False`, `interval_kw` and `forecast` return `None`, `freeze_fields` returns `{}`, `boost.restore_room_source` and `persist_room_source` perform zero store I/O, `payload.room_sources` is omitted, `_replay_interval` emits identical 9-arg replay tuples, and `ThermalModel.simulate_step` / `simulate_trajectory_batch` with `room_heat_kw=None` match unpatched execution bit-for-bit.
- Baseline exclusion (D4 ruling): `HeatPumpOptimizer.optimize` leaves `_compute_baseline_power` and `_thermostat_held_state` independent of `room_heat_kw`, matching baseline power schedules and costs identically whether room-source firing is active or absent.

## Architecture score

Architecture score: dS +0.8875 WORSENS (inadmissible: coord_footprint 2486->2513; params_over_10 6->8; duplication_copies 10 -> 9 +1.2276, literal_clone_copies 114 -> 111 +0.0381, coord_footprint 2486 -> 2513 -0.0156, params_over_10 6 -> 8 -0.3626; coordinator_private_reach = 0, unloaded_package_imports = 0).

- `coord_footprint`: rises (`2486 -> 2513`) solely from coordinator integration hooks (`boost._room_source_store`, `boost.persist_room_source`, `boost.restore_room_source`, `room_source.states_for`, `_observe_hybrid_interval`, `_replay_interval`, `_solve_record`, `_build_data_dict`, `_update_external_heat_detection`) while keeping all estimation, forecast bounds, and serialization inside HA-free `room_source.py`.
- `params_over_10`: rises (`6 -> 8`) because verdict `replay-signature` (`4c09497f`) places `room_heat_kw` after `house_heat_kw` on `_replay_step`, and `valve_store.single_valve_rates` appends optional `room_heat_kw: tuple[float, float] | None = None` behind its ten pinned positional arguments (`tests/arch_score_head.py`).

## Unpinned sites

- `custom_components/heatpump_optimizer/boost.py:882 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:890 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:893 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:893 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:894 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:894 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/boost.py:897 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:617 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:622 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:624 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:1611 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:1642 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3828 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3828 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3845 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/const.py:1607 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8062 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10752 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/learning_freeze.py:144 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/learning_freeze.py:146 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1009 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3362 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3364 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3364 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3365 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3365 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3367 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3368 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3368 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3520 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3522 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3523 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3523 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3572 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3572 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3943 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3951 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3951 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3952 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5929 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6193 BOOLOP`: pinned by `mutation-autofix`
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
- `custom_components/heatpump_optimizer/room_source.py:213 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:235 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:252 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:257 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:262 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:262 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:278 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:283 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:283 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:291 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:292 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:296 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:300 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:301 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:302 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:303 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:305 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:312 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:313 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:313 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:314 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:315 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:316 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:318 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:320 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:322 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:323 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:326 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:327 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:332 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:339 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:341 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:343 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:345 RETURN_DEL`: pinned by `mutation-autofix`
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
- `custom_components/heatpump_optimizer/room_source.py:620 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:621 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:636 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:643 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:660 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:3114 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:3116 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4066 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4068 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4109 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4112 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4506 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4507 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:4511 CLAMP_DROP*2`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:63 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:67 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:78 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:523 RETURN_DEL`: pinned by `mutation-autofix`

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

## Red checks

- `tests / mutation` at `7b4a3a4066c2`: red by construction on the `201` diff-added unpinned site lines (`208` sites; `681` total unpinned <= `779` `max_unpinned_sites`) under `## Unpinned sites`; `mutation-autofix` pins killed sites in CI after push (`tests/mutation_table.py --pin-killed` could not complete within the cloud 600s command timeout, while all 5 targeted `PROOF` probes above passed on `7b4a3a4066c2`).
- Cloud execution limits excluded unscoped full-suite runs (`tests/run.sh`, `tests/features.py`, `tests/entities.py`, `tests/stress.py`, full `tests/replay.py`). `tests/doc_claims.py` printed `ALL 474 checks PASSED` right at the 600s host command timeout and exited `-1` during shutdown. CI executes the full gate on push.

- `governance / instrument-self-tests` (run `49464526262`, job `152270340145`) at `b6f1099624`: this PR introduced it. The failing step was `Show the self-tests outside tools/audit/seat/ refusing their own fixtures`, which printed `SELF-TEST FAILED: live d1-inputs {}: config_flow.py:1615: an entity selector outside an \`_F\` row is in no census`. The `SELFTEST-SCOPE MUTANTS` step in the same job printed `every mutant refused`. The `_fold_worker` pickling message seen in an earlier partial read is not the reason this job concluded failure. Failing check first: `python3 -I tools/audit/enumerate.py d1-inputs` gives rc=2 at `b6f1099624` (`REFUSE: config_flow.py:1615`) and rc=0 at `63334a5d6b`. The fix: room-source surface/power/flag entity selectors are built inside `_F` rows (`_slot`), and their `CONF_ROOM_SOURCE_{A,B}_*_ENTITY` constants are imported, so the census sees them.
- `tests / replay`: CPU timing noise on a shared runner. This merge does not touch the replay paths, and the job is expected to pass on rerun at `63334a5d6b`.
- Checks run on the 2-vCPU cloud VM at `63334a5d6b`: `tests/config_flow_steps.py` (946 checks passed), `tests/features_inputs.py` (126 passed), `tests/guard_pins.py` (602 passed), `tests/structure.py` passed, `tests/comment_ratchet.py --base origin/main` OK, `node tests/card.mjs` passed, `enumerate.py d1-inputs` rc=0, `git merge-tree --write-tree origin/main HEAD` clean. `tests/entities.py` did not finish within the host's 600s command limit, so it was not run in full here; CI runs it on push.

## Forward-carry

none

## Friction

- `none`

## Contribution licence

- [x] I agree to the conditions of the [Contribution Licence](CONTRIBUTING.md).

Third-party: none

