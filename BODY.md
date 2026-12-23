Implements `R12-SEAM-entity-metadata` per approved design `cdc0068ede8bd0fb5e51b6218b7c3ba8314b1f29` (`design-verdict/dr-r12-seam-entity-metadata` `3cf8c66edb4e`), `ADR-R12-011` and `ADR-R12-029`.

Closes #4363
Closes #4364
Closes #4365
Closes #4366
Closes #4471
Closes #4472
Closes #4473
Closes #4474
Closes #4740
Closes #4768

- `#4363`: `"unknown"` leaves `OPTIMIZATION_MODE_STATES`, `HEAT_PUMP_ACTION_STATES`, `icons.json` and all 7 catalogues; the two sensors return `None` without data. `hybrid_source.sensor_value` publishes `availability_unknown`, while `REASON_UNKNOWN` stays `"unknown"` for `availability_reason()` and `freeze_reason`. The duty verdict is `unmeasured`; a persisted `"unknown"` row loads under the new name through `STORED_VERDICTS` / `VERDICT_ALIASES`, not into quarantine.
- `#4472`: `PredictiveInsightSensor` is an ENUM over `PREDICTIVE_INSIGHT_STATES`, with state icons and labels in all 6 languages. **Published value change**: `"no forecast"` becomes `"no_forecast"`.
- `#4471`: `RoomSpreadSensor` declares `_TEMPERATURE_DELTA` (`None` at the Home Assistant floor, as its siblings do).
- `#4473`, `#4366`: the two learner resets are `CONFIG`, finalize-debug is `DIAGNOSTIC` and enabled by default only while a debug collector exists.
- `#4474`: four stateful binary sensors get a neutral `default` icon and a `state.on` icon.
- `#4364`, `#4365`: the hybrid sensor's display name differs from its switch in all 7 catalogues; `DeviceInfo.name` is `entry.title`, else the fixed name. **`entity_id`s stay on the fixed prefix**: `ADR-R12-011` alternative (b) refuses the rename the group brief's wording suggests, so `requested_entity_id_collisions` reads the same at both ends.
- `#4740`, `#4768`: neither class has an enumerator, so each closes on its members and an executable sweep with a planted null control in `tests/entities.py` (`ADR-R12-029`).

Alternatives not taken are in the design's section 4. No carries are routed to this group.

## Head

fc7825753d5725abf27fe6a584345d6288f9c1b9

Base (`origin/main`): `7aaeca63f471`, merged into the earlier build `e844b1fd9dd5`. The one conflict, the tail of `tests/entities.py`, keeps both sides' blocks (this group's sweeps and `#4674`'s dead-symbol checks). Measured 2026-12-23T01:16Z.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 7aaeca63f471...HEAD --cmd "env PYTHONPATH=tests/hastub python3 tests/block_duty.py"`:

- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:234 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:250 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:670 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:250 GUARD_OFF: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:253 GUARD_OFF: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:254 RETURN_DEL: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:256 RETURN_DEL: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`

By hand, one mutant per run, over a slice of `tests/entities.py` (its fixture header, the `#558 D3 enumerated sensor states` block and this group's block; two statements of the first block need state outside the slice and were skipped). The slice is green on the head and on an inert edit:

| mutant | check that goes red |
|---|---|
| `custom_components/heatpump_optimizer/const.py:1832 LINE_REVERT` | killed by `tests/entities.py`: "declares nothing beyond what its producers emit" |
| `custom_components/heatpump_optimizer/coordinator.py:4301 LINE_REVERT` | killed by `tests/entities.py`: "device_info.name follows entry.title" |
| `custom_components/heatpump_optimizer/hybrid_source.py:91 LINE_REVERT` | killed by `tests/entities.py`: `ValueError`: `availability_unknown` is outside the options |
| `custom_components/heatpump_optimizer/hybrid_source.py:559 RETURN_DEL` | killed by `tests/entities.py`: the dr-4 enum check, and "sensor_value maps it to 'availability_unknown'" |
| `custom_components/heatpump_optimizer/sensor.py:468`, `:940`, `:1400 RETURN_DEL` | killed by `tests/entities.py`: "every declared state survives Home Assistant's own enum validation" |
| `custom_components/heatpump_optimizer/sensor.py:1411 LINE_REVERT` | killed by `tests/entities.py`: `ValueError`: `unknown` is outside the options |
| `custom_components/heatpump_optimizer/sensor.py:1387`, `:1388 STMT_DEL` | killed by `tests/entities.py`: "declares the enum device class"; "declares exactly its measured states" |
| `custom_components/heatpump_optimizer/sensor.py:798 STMT_DEL` | killed by `tests/entities.py`: "every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA" |
| `custom_components/heatpump_optimizer/button.py:214`, `:235`, `:293 STMT_DEL`, `:302 RETURN_DEL`, `:302` forced `True` | killed by `tests/entities.py`: "learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector" |

Outside the slice: `custom_components/heatpump_optimizer/store.py:52 LINE_REVERT` is killed by `tests/block_duty.py` (`NameError`), `hybrid_source.py:558 RETURN_DEL` is killed by `tests/features_model.py` and `tests/features_surface.py` (`UnboundLocalError`), `sensor.py:1411 RETURN_DEL` by `tests/typing_ruler.py` (`by_code[return] did not grow`).

## Null control

- The slice with `custom_components/` taken from `origin/main` fails on the room-spread device class, then stops at the missing `PREDICTIVE_INSIGHT_STATES`: the tests are red without the fix.
- Every harness under `## Figures` was run on `origin/main` as well; the left-hand number is that reading, so main has fixed none of these another way.
- Two entries with equal titles still share a device name, which the `#4768` check asserts.
- Counters the fix must not move read the same at both ends: `sensor_config_category`, `violations`, `family_split_*`, `not_following`, `moved_without_source`, `entities_total`.
- Legacy `"unknown"` duty rows load; an invalid verdict, an off-grid start and a clamped future row are still rejected (`tests/block_duty.py`).

## Figures

`origin/main` `7aaeca63f471` -> head. Harnesses are the finders' own, byte-identical to their refs. Main's `#4674` removed `const.PLATFORMS`, which they read, so each was launched with that one name set from `heatpump_optimizer.PLATFORM_LIST` at both ends (`roster.py` runs without it).

- `$EXPORT/D8-k1/harness/follow.py --rows` (`r12pre/find/D8-k1` `47b6e5cc7c78`, sha1 `7befcb2ee91eea661716ee218f9d9095cafedbd1`): `state_reserved_word 27 -> 0`, `avail_true_none 303 -> 330` (the same 27 cells, now `None`), `not_following=53`, `moved_without_source=29` at both ends.
- `$EXPORT/D8-k2/harness/m3.py` (`r12pre/find/D8-k2` `7f1ca3232762`, sha1 `00a3bb24d8c67e3fdb8cbad5db660bc4c73dee20`): `dup_name_global_{da,de,en,fi,nb,sv} 1 -> 0`, `family_split_*=0`.
- `$EXPORT/D8-k2/harness/two_entries.py` (same ref, sha1 `638a058f619e73042714846c16a227789944f4f4`): `friendly_name_collisions 84 -> 0`, `device_name_ignores_conf_name 2 -> 0`, `requested_entity_id_collisions 84 -> 84`.
- `$EXPORT/D8-k3/harness/roster.py` (`r12pre/find/D8-k3` `847b353897fb`, sha1 `33ddd3c81c2bb58744f18a80a92f902f40ebd59a`): `option_gated_enabled_dead 1 -> 0`, `enabled_default 64 -> 63`, `debug_alive_but_disabled=0`, `entities_total=84`.
- `$EXPORT/D10-k2/harnesses/g3_entity-device-class.py` (`r12pre/find/D10-k2` `8401f8c88dbc`, sha1 `c565df1f6120ea3ec2830bca030d3a01d3460341`): `temp_unit_without_temp_class 1 -> 0`, `unit_mapped_no_class 9 -> 8`, `closed_set_undeclared_states 5 -> 0`, `closed_set_untranslated_state_entries 35 -> 0`.
- `$EXPORT/D10-k2/harnesses/g3_entity-category.py` (same ref, sha1 `c2e4f0690b5b28de1023ece657b20936588bf847`): `learner_maintenance_buttons_uncategorised 3 -> 0`, `uncategorised_total 65 -> 62`, `sensor_config_category=0`.
- `$EXPORT/D10-k2/harnesses/g3_icon-translations.py` (same ref, sha1 `7b9f63381b7d5b897dceac2a44c0602932557637`): `stateful_dc_frozen 4 -> 0`, `violations=0`.
- `python3 tests/structure.py`: ratchet passed, no raise; `module_excess_loc=21510` at zero headroom, lowered from main's `21519`.
- `python3 tools/audit/archscore/score.py --diff 7aaeca63f471 HEAD`: `dS +0.0000 NULL`, `shape_copies 29 -> 27`.
- `python3 tests/ha_floor.py check`: `missing=0 unrecorded=0`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: regenerating `claims.json` and `claims.md` leaves the tree clean.
- `python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`. Six `coord_*` claims, direction stated per line.
- `python3 tools/pr/ci_predict.py --base origin/main`: the six sites under `## Unpinned sites`; no closures, fast, governance or instrument red predicted.
- `python3 tests/closure.py select --diff 7aaeca63f471`: `MODE: SCOPED -- 41 script(s) run, 3 scoped out`. Every script it names was run at the head with `GOLDEN_MODE=drift` against the merge base, in parallel rather than under one `tests/run.sh`: all 41 exit 0 (`tests/stress.py` `ALL 133 STRESS CHECKS PASSED`). Among them `tests/entities.py` `ALL 3264 ENTITY CHECKS PASSED`, `tests/block_duty.py` `ALL 283`, `tests/doc_claims.py` `ALL 476`, `tests/features_plan.py` `ALL 364`, `tests/features_surface.py` `ALL 845`, `tests/features_model.py` `ALL 332`, `tests/typing_ruler.py` `ALL 12`; `tests/features.py`, `tests/golden.py` and `tests/env_drift.py --all` exit 0.
- `bash tools/pr/prepr.sh BODY.md` with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` (scoped; its log reads `skip code-keyed steps`, so it writes no receipt ref): `PRE-PR: fc7825753d5725abf27fe6a584345d6288f9c1b9 000000000000000000 rc=0`.

Behaviour per supported setup:

| setup | what differs |
|---|---|
| every setup, including no DHW, one zone, several zones, combi tank and separate tanks | before the first plan, heat pump action and optimization mode read `None`; an empty forecast reads `no_forecast`; finalize-debug is registered disabled. Nothing here branches on DHW, zone count or tank layout; the six coordinator goldens (`coord_minimal` and `coord_grid_fee` without DHW, `coord_dhw`, `coord_two_zone`, `coord_all_features`, `coord_pv_forecast_sensor`) move on the same two string leaves only |
| room thermometer list | room spread carries the temperature-delta class; without a list the sensor does not exist |
| hybrid second heat source | an unreadable season switch reads `availability_unknown`; the sensor's name differs from the switch's. Without it neither exists |
| pump duty control on | an unmetered step with no tank rise reads `unmeasured`, legacy rows included. Off: no such sensor |
| debug collection on at setup | finalize-debug is registered enabled |
| two entries | distinct titles give distinct device and friendly names; entity ids are suffixed by Home Assistant as before |

## Red checks

- `tests / mutation`: red until `mutation-autofix` pins the six sites under `## Unpinned sites`. The cheaper detector already exists and ran before this handoff (`tools/pr/ci_predict.py`); it is a warning because the pin is the autofix's to write.

## Unpinned sites

Each is killed, as the instrument named shows, and awaits its pin from `mutation-autofix`:

- `custom_components/heatpump_optimizer/duty_ledger.py:250 GUARD_OFF`: killed by `tests/block_duty.py`.
- `custom_components/heatpump_optimizer/duty_ledger.py:253 GUARD_OFF`: killed by `tests/block_duty.py`.
- `custom_components/heatpump_optimizer/duty_ledger.py:256 RETURN_DEL`: killed by `tests/block_duty.py`.
- `custom_components/heatpump_optimizer/hybrid_source.py:557 GUARD_OFF`: killed by the `tests/entities.py` slice (`NameError`).
- `custom_components/heatpump_optimizer/hybrid_source.py:559 RETURN_DEL`: killed by the `tests/entities.py` slice.
- `custom_components/heatpump_optimizer/sensor.py:1411 RETURN_DEL`: killed by `tests/typing_ruler.py`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

