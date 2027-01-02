# Design / Pre-Study: `R13-NZONE-FORM` (Forms, Bindings, Card Row, and 6-Language Words)

- **Bases read:** `ROOM-LAW` `d54587cec616` (`room_law.py`, `room_alloc.py`, `zone_flow.py`, `zone_answers.py`, `zone_groups.py`, `config_flow.py`, `modbus_prefill.py`, `strings.json`, `translations/*.json`); `NZONE-PUBLISH` `29bf5b4a4d4c` (`payload.py`, `published_plan.py`, `rooms.py`, `heatpump-optimizer-card.js`); design note `origin/design/r13-nzone-room-law` (`357080e8c3`); roster `origin/handoff/audit-r13-roster`.
- **String table:** [STRINGS_PLAN.tsv](STRINGS_PLAN.tsv) (36 keys across `en`, `sv`, `de`, `fi`, `nb`, `da`, verified for placeholder parity).
- **Conventions note:** `R13-CLEAR-FIRST-SETUP` is not present under that ID in `origin/handoff/audit-r13-roster:dev/programme/rosters/wave-r13-groups.json`; this design checks against `R13-INPUT-RANKING`, `R13-FIRST-HOUR`, and existing `zone_flow.py` / `tests/config_flow_steps.py` conventions.

## 1. Prerequisites and defects already present on `d54587cec616`

1. **`R13-NZONE-FORM` waits on:** `R13-CARD-HOUSE-ZONES`, `R13-NZONE-ACTUATION`, `R13-SEAM-STEP-PASS`, `R13-SETTINGS-TABLE`.
2. **One-floor + zone-groups `WRITE_TARGET_FLOW` bug (carry from `R13-ONE-ENGINE-END`):**
   - `coordinator.py:5230`, `emitters.py:709`, and `services.py:1056` already use `params.several_zones` (`thermal_model.py:663-665`: `len(zone_groups) > 1 if zone_groups else two_zone_enabled`).
   - Three sites still check `.two_zone_enabled` and refuse a one-floor house with 2+ zone groups: `config_flow.py:2462`, `config_flow.py:3733`, and `modbus_prefill.py:252`.
   - Fix all three to read `.several_zones`. Keep error key `flow_target_needs_two_zone` to avoid breaking existing assertions; update its 6-language wording in `STRINGS_PLAN.tsv` to name both two-zone model and zone groups.
3. **Missing `sensor_entity` field (carry from `R13-INPUT-RANKING` design review note 4):**
   - `ZoneGroupSpec.sensor_entity` exists (`zone_groups.py:104`, validated `:198-199`) and `inputs.py:1551` reads it, but `zone_answers.py:43-53` and `zone_flow.py:182-235` do not expose it. Expose optional `zone_sensor_entity` (`suggested_value`, never `default`, so clearing removes it).
4. **Buffer-tank predicate:**
   - `thermal_model.py:317-328` defines `buffer_is_store` as `mixing_valve.is_throttling(mixing_valve_mode) and volume >= BUFFER_STORE_MIN_VOLUME (100 L)`. On a direct house with no throttling valve, `buffer_is_store` is always `False`, even if a buffer tank is present.
   - Do not reuse `buffer_is_store` silently to gate `zone_min_flow_share`. Confirm or introduce one shared predicate (e.g., `has_buffer_tank` in `room_alloc.py` or `thermal_model.py`) consistent with `room_alloc.refusal` (`room_alloc.py:73-81`, `"minimum_flow"` when `sum(shares) < 1.0`).

## 2. One-source-of-truth bindings

No `services.yaml` service edits zone groups on `d54587cec616` (only `inter_zone_heat_transfer` at `services.yaml:146`); do not add a duplicate service. Define each constant once:

| Fact | Single owner | Consumers |
| --- | --- | --- |
| `CONF_ROOM_CONTROL_ENABLED` (`False`), `CONF_ROOM_CONTROL_OVERRIDE` (`False`) | `const.py` | `entry_config.py`, `zone_flow.py`, `room_actuation.py` |
| `ZONE_CONTROL_MODES = ("monitor", "valve", "climate")`, `ZONE_FORM_CONTROL_MODES = ("monitor", "climate")` | `zone_groups.py` | `_read_actuation_slot` (`zone_groups.py:151`), `room_alloc.controlled` (`room_alloc.py:70`), `zone_answers.py`, `zone_flow.py`, `tests/features_surface.py` card check |
| `MIN_FLOW_SHARE_BOUNDS = (0.0, 1.0)` (UI renders `0–100 %`, converts `/ 100.0` once in `zone_answers.py`) | `zone_groups.py` | `_read_actuation_slot` (`zone_groups.py:154`), `zone_flow.py` |
| `SHADOW_DAYS_REQUIRED = 7`, `SHADOW_DAYS_WINDOW = 10`, `SHADOW_GAIN_THRESHOLD_PCT = 1.0` | `room_alloc.py` | `zone_control_confirm` placeholders, `ZoneView` shadow fields, card row |
| `ZONE_REFUSAL_REASONS = ("throttled_valve", "minimum_flow", "pump_not_driven")` | `room_alloc.py` | `room_alloc.refusal` (`room_alloc.py:76-81`), `strings.json` / `card.js` comparison check |

`zone_answers.build_groups` (`zone_answers.py:136-171`) must write `sensor_entity` and the `monitor`/`climate` fields of `actuation_slot` while continuing to preserve `valve_entities`, `control_mode == "valve"`, `slab_*`, `bypasses_valve`, `exposure_factor`, and `adjacency` untouched (bare valves belong to `R13-NZONE-BARE-FORM`).

## 3. Exact flow steps and field order

Matches existing `zone_flow.py` rules: `_box(bounds, unit)` with `step: "any"`, `suggested_value` (never `default`) for clearable optional fields, `translation_key` matching field name, and `tests/config_flow_steps.py:5784` `transient` registration for non-stored navigation/confirmation fields (`zone_pick`, `zone_control_override_confirm`). Mandatory and optional fields are labelled alike per `R13-INPUT-RANKING`.

### Step A: `zone_groups` (list + house-level control switch)

Description placeholders: `{zones}` (existing) plus compact shadow/refusal summary line when `room_control_enabled` or shadow data exists.

| Order | Field | Required? | Selector / Default | Notes |
| ---: | --- | --- | --- | --- |
| 1 | `room_temperature_entities` | Optional (setup only) | Existing `_zone_rooms_widget` | Unchanged (`zone_flow.py:246-253`). |
| 2 | `zone_pick` | Required (transient) | `SelectSelector` (`zone_1..N`, `add`, `done`, `clear`), default `done` | Unchanged (`zone_flow.py:133-138`). |
| 3 | `room_control_enabled` | Optional | `BooleanSelector`, default `False` | Off by default. Turning off takes one submit (owner ruling, 2 Jan 2027). |
| 4 | `room_control_override` | Optional (shown only when `days_counted < 7` and at least one zone selects `climate`) | `BooleanSelector`, default `False` | Triggers Step C (`zone_control_confirm`) before saving `room_control_enabled=True`. |
| 5 | `after_save` | Optional (options only) | Existing `_zone_form` routing | Unchanged (`zone_flow.py:289-294`). |

Save-time checks on `PICK_DONE`:
- Existing: `zone_no_emitter`, `zone_groups_refused` (`zone_flow.py:162-167`).
- New: if any zone uses `climate` and house lacks a buffer tank and `sum(min_flow_share) < 1.0`, fail with `zone_flow_share_total` (`{share_pct}`).
- If `room_control_enabled=True` and `days_counted < SHADOW_DAYS_REQUIRED`: route to `zone_control_confirm` when `room_control_override=True`; otherwise save `room_control_enabled=False` or surface refusal until shadow completes or override is confirmed. (Safety limits — lowest room temp, minimum flow, wrong model — remain active regardless of override.)

### Step B: `zone_group` (one zone editor)

| Order | Field | Required? | Selector / Storage | Notes |
| ---: | --- | --- | --- | --- |
| 1 | `zone_label` | Required | `str` (`<= LABEL_MAX_CHARS = 40`) | Unchanged (`zone_flow.py:215`). |
| 2 | `zone_rooms` | Optional | `EntitySelector(include_entities=free, multiple=True)` | Unchanged (`zone_flow.py:217-220`); must contain exactly 1 entity when `zone_control_mode == "climate"`. |
| 3 | `zone_sensor_entity` | Optional | `EntitySelector(domain="sensor", device_class="temperature", multiple=False)`, `suggested_value` | New (`R13-INPUT-RANKING` note 4). Clearing stores `None`. |
| 4 | `zone_emitter` | Required | `SelectSelector(EMITTER_KINDS)`, default `"direct"` | Unchanged (`zone_flow.py:221-225`). |
| 5 | `zone_area_m2` | Required | `_box(AREA_M2, "m²")`, default `20.0` | Unchanged (`zone_flow.py:227`). |
| 6 | `zone_loss_factor` | Required | `_box(LOSS_FACTOR)`, default `1.0` | Unchanged (`zone_flow.py:228`). |
| 7 | `zone_day_c` | Optional (required if `emitter == "none"`) | `_box(TARGET_C, "°C")`, `suggested_value` | Unchanged (`zone_flow.py:229`). |
| 8 | `zone_night_c` | Optional | `_box(TARGET_C, "°C")`, `suggested_value` | Unchanged (`zone_flow.py:230`). |
| 9 | `zone_control_mode` | Required | `SelectSelector(ZONE_FORM_CONTROL_MODES)`, default `"monitor"` | New. Only `"monitor"` and `"climate"` offered; `"valve"` stays untouched if already stored. |
| 10 | `zone_climate_entity` | Conditional (when `control_mode == "climate"`) | `EntitySelector(domain="climate", multiple=False)`, `suggested_value` | New. Must be unique across all zones (`zone_thermostat_taken`). |
| 11 | `zone_min_flow_share` | Conditional (required when `control_mode == "climate"` and no buffer tank; optional otherwise) | `_box((0.0, 100.0), "%")`, `suggested_value` | New. Stored as `min_flow_share / 100.0` (`0.0..1.0`). |
| 12 | `zone_remove` | Optional (existing zone only) | `BooleanSelector`, default `False` | Unchanged (`zone_flow.py:231-232`). |

Note on HA dynamic visibility: Home Assistant `config_flow` forms do not hide field 10/11 client-side until submit; show fields 10 and 11 when editing a zone with `zone_control_mode == "climate"` (or always with clear `data_description`, matching `zone_flow.py` simplicity) and validate server-side with field-level errors (`zone_control_needs_one_room`, `zone_control_needs_thermostat`, `zone_thermostat_taken`, `zone_flow_share_needed`). Check existing `config_flow` patterns in `R13-SETTINGS-TABLE` when implementing.

### Step C: `zone_control_confirm` (early-override warning, owner ruling 2 Jan 2027)

Shown only when `room_control_enabled=True` AND `room_control_override=True` AND `days_counted < SHADOW_DAYS_REQUIRED`.

- **Placeholders:** `{days_counted}`, `{needed}` (`7`), `{window}` (`10`), `{no_run_days}`, `{gain_text}` (gain % so far or `"no run"` / `"no gain"`), `{emitter_status}` (measured/confirmed vs estimated).
- **Single transient required field:** `zone_control_override_confirm` (`BooleanSelector`, default `False`). Submit with `False` returns `zone_override_confirm_needed`.
- **Behaviour:** does not lift lowest room temperature, minimum flow, or wrong-model stops; the "none of ten" staying rule starts on day one.

## 4. Card row (`heatpump-optimizer-card.js`) on `NZONE-PUBLISH` (`29bf5b4a4d4c`)

`payload.py:1162-1185` (`29bf5b4a4d4c`) adds `ZoneView` inside `ZonesView.zones`. Extend `ZoneView` with optional fields (staying within the 16,384-byte limit at 32 zones — verify byte size when `R13-NZONE-FORM` implements):

- `control_mode: Literal["monitor", "valve", "climate"]`
- `control_state: Literal["off", "shadow", "active", "override", "refused", "paused"]`
- `shadow_days: int | None` (days counted, gain > 1 %, run finished, emitter confirmed)
- `shadow_no_run_days: int | None` (shown separately from `no gain`)
- `shadow_gain_pct: float | None`
- `emitter_confirmed: bool`
- `refusal_reason: str | None` (`throttled_valve`, `minimum_flow`, `pump_not_driven`)

Render one compact status line in `zoneFacts` (`card.js:7282` on `29bf5b4a4d4c`) using the `card.STRINGS` keys from `STRINGS_PLAN.tsv`:
- Off -> `setup.zone_control_off`.
- Shadow -> `setup.zone_control_shadow`, plus `setup.zone_control_no_run` when `shadow_no_run_days > 0`, or `setup.zone_control_no_gain` when runs finished with `<= 1 %` gain, plus `setup.zone_emitter_confirmed` / `setup.zone_emitter_unconfirmed`.
- Active / Override -> `setup.zone_control_active` or `setup.zone_control_override` (keeping warning visible) + `setup.zone_control_turn_off_hint` (one-step Configure -> Zone groups hint; HA has no deep link into an options step).
- Refused -> matching `setup.zone_control_refused_*`.

Add a comparing check in `tests/features_surface.py` so `ZONE_CONTROL_MODES` and `ZONE_REFUSAL_REASONS` stay locked between Python and the card.

## 5. Parity, goldens, and tests required at build time

1. Mirror all `config+options` rows of `STRINGS_PLAN.tsv` into `strings.json` and `translations/{en,sv,de,fi,nb,da}.json`; mirror `card.STRINGS` rows into all 6 language maps in `heatpump-optimizer-card.js`.
2. Register `zone_control_override_confirm` (and `zone_control_confirm` step) in `tests/config_flow_steps.py:5784` `transient`.
3. Update `tests/golden/config_flow.json` for the new fields on `zone_groups`, `zone_group`, and `zone_control_confirm`.
4. Tests: one-floor + 2 zone groups accepts `WRITE_TARGET_FLOW` (`config_flow.py:2462,3733`, `modbus_prefill.py:252`); `zone_sensor_entity` save/clear round-trip; `climate` requires 1 room + 1 unique thermostat; without buffer tank requires `min_flow_share` and sum >= 100 %; override confirmation required before day 7, safety limits stay on, `no run` distinct from `no gain`; `ZoneView` byte budget <= 16,384 bytes at 32 zones.

## 6. Not done / deferred

- `R13-NZONE-BARE-FORM` (bare valves without thermostat: setup test, per-valve warning acceptance, `control_mode="valve"`).
- `R13-CLEAR-FIRST-SETUP` conventions (no group with that ID in `origin/handoff/audit-r13-roster`).
- Runtime Python/JS edits, `tests/golden/config_flow.json` updates, and 32-zone byte-size measurement (this is a design/pre-study).
- Native-speaker review of `sv`, `de`, `fi`, `nb`, `da` copy before merge.
