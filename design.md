# Design: `R12-SEAM-inputs-freshness` (Round 3)

- **Base SHA (`origin/main`):** `89df4c1b29d87e25e92ff3b0a435cff51c461535`
- **Previous draft:** `cdbd256069664b3b68c373aae27713d44ae7678c` (verdict `af8582e4e04a8e332c6b2169d333d3827163e380` at `design-verdict/R12-SEAM-inputs-freshness-r2`: `revise architecture-unsound`; prior draft `0930470b11f40149d79fae8982c54c3409e5e822`, verdict `e446b9f97f87cbce6df714e943e21e8e1c00efc5`)
- **Plan ref (`origin/plan/r12`):** `dd41518ab807d4b350b464bc223a22786fb45738` (`dev/audit/rounds/round12/plan/PLAN.md`, `ADR-R12-002`, `ADR-R12-020`, `ADR-R12-029`)
- **Prework refs (both based on `346ae68de9`):**
  - `origin/prework/r12/4491` (`1bca86c9e983222e63989fb052e6d04f7bcb365e`, `READY` — starting point per `ADR-R12-020`; delete `PREWORK.md`, record 4 improved structure metrics)
  - `origin/prework/r12/4492` (`b95490fa63043d199eb3170991095f4d9490c62d`, no `STATUS` line — unreviewed delta; core `_fabricated_forecast` / `_solar_radiation_forecast` shape adopted and re-verified at base)
- **Open predecessor/sibling PR:** PR #4811 (`fix/r12-seam-inputs-guards`, `221809091e`) — touches `inputs.py:920-970` and `:1245-1425`, disjoint from `:1211` and `:333`.
- **Issues (13):** `#4491`, `#4492`, `#4446` (merged into `#4492`), `#4487`, `#4495`, `#4488`, `#4490`, `#4563`, `#4493`, `#4494`; class roll-ups `#4764` (`R12-N-staleness`), `#3774` (`N-staleness`), `#4754` (`R12-N12-fabricated-fallback`).
- **Size:** L. **Roster `after`:** `[]`. **Downstream `after`:** `R12-NZONE-CYCLE-SURFACE`, `R12-CLASS-CLOSE-PRODUCT`.

## 1. Owning Seam & Boundaries

Single owner per `ADR-R12-002` and `tests/seam_map.json`:

- **Age gate & health owner:** `custom_components/heatpump_optimizer/inputs.py` (`InputReader`, `entry_reader`, `StateLookupHass`, `age_limit_for`, `InputReturnWatch`; `inputs.py:357` and `log_latch.py:52` stay unchanged). Every live read passes `InputReader`'s age, on-change, future-stamp (`:1211` enforced independently of `limit`), unit, and plausibility gates; no module ages a state outside it.
- **Age & plausibility table owner:** `custom_components/heatpump_optimizer/const.py` (`INPUT_MAX_AGE_MINUTES`, `INPUT_ON_CHANGE_MAX_AGE_MINUTES`, `INPUT_PLAUSIBLE_RANGE_C`).
- **Cycle orchestration, publication & settlement:** `custom_components/heatpump_optimizer/coordinator.py` (passes one `reader` to `_update_external_heat_detection` before storing `_input_health` and arming `_input_returns`; publishes `None` when a configured irradiance or grid-fee entity yields no reading; never fabricates a fallback trajectory or `0.0` money figure).
- **Ledger & scenario settlement refusing explicit `None` fee:** `custom_components/heatpump_optimizer/ledger.py` (`observe_spot_and_settle_savings`) and `custom_components/heatpump_optimizer/scenario_savings.py` (`book_interval`) refuse to book savings when `"grid_fee"` is explicitly `None` (or non-finite), while distinguishing an absent `"grid_fee"` key (`0.0`) so legacy unit-test dicts stay intact.
- **Pure callers delegating to `InputReader`:** `freq_control.py` (`resolve_reading`), `quiet_windows.py` (`_power_entity_kw`, `measured_ceiling_kw`, `silent_cap_kw`, `compose`, `compose_with_silent`), `running_signal.py` (`source`). `freq_control.py` and `quiet_windows.py` stay Home-Assistant-free (no `dt_util` import); callers pass `reader` (with `now=dt_util.utcnow`).
- **Schema:** `custom_components/heatpump_optimizer/payload.py` (`ThermalView.solar_radiation`, `ThermalView.solar_heat_gain`, `GridView.current_grid_fee` become `float | None`).
- **No `tests/seam_map.json` change:** no methods are added to or removed from `HeatPumpOptimizerCoordinator`. No new `self._*` attribute is added (`coordinator_attrs` stays `132`).

```mermaid
sequenceDiagram
    participant C as coordinator.py
    participant R as inputs.InputReader
    participant T as const.py tables
    participant E as external_heat / room_source
    participant F as freq_control / quiet_windows / running_signal
    participant W as InputReturnWatch
    participant L as ledger.py / scenario_savings.py

    C->>R: entry_reader(hass, config, now=dt_util.utcnow)
    C->>R: read(solar, grid_fee when mode==entity, ...)
    R->>T: age_limit_for + INPUT_PLAUSIBLE_RANGE_C
    Note over R: _age_gate checks self.enabled and future (independent of limit)
    C->>E: _update_external_heat_detection(reader)
    E->>R: read(room_source_*, valve_outlet, wood_*, disinfection, external_heat)
    C->>W: _input_health = reader.health; arm(reader.health)
    C->>F: resolve_reading / compose_with_silent -> compose -> silent_cap_kw -> measured_ceiling_kw -> _power_entity_kw(..., reader=r)
    F->>R: read / read_state_power_kw
    C->>L: pending["grid_fee"] is None -> refuse grid_fee, savings_*, scenario_* (never 0.0)
```

## 2. Minimal Clean Design (by issue)

### A. Freshness tables, future-stamp gate & barriers (`const.py`, `inputs.py`, `tools/audit/classes/n_staleness.py`)

Add five missing keys to `INPUT_MAX_AGE_MINUTES` and `INPUT_ON_CHANGE_MAX_AGE_MINUTES`, and `CONF_DHW_INLET_ENTITY` to `INPUT_PLAUSIBLE_RANGE_C`:

| Key | Polling (`INPUT_MAX_AGE_MINUTES`) | On-change (`INPUT_ON_CHANGE_MAX_AGE_MINUTES`) | Range / rationale |
|---|---:|---:|---|
| `CONF_DHW_INLET_ENTITY` (`#4563`) | `1440.0` | `math.inf` | `DHW_INLET_RANGE_C = (-5.0, 35.0)` in `INPUT_PLAUSIBLE_RANGE_C`; quiet probe holds ground temp >24 h |
| `CONF_COMPRESSOR_FREQ_ENTITY` (`#4488`) | `30.0` | `math.inf` | matches `CONF_POWER_ENTITY`; idle `0 Hz` holds overnight, dead poll stops at 30 min |
| `CONF_COMPRESSOR_FREQ_SENSOR` (`#4488`) | `30.0` | `math.inf` | same as above |
| `CONF_PV_EXPORT_PRICE_ENTITY` (`#4495`) | `26 * 60.0` | `math.inf` | daily-price class matching `CONF_HYBRID_SOURCE_COST_ENTITY` (`const.py:1964`) |
| `CONF_GRID_FEE_ENTITY` (`#4487`) | `26 * 60.0` | `math.inf` | daily/tariff class; constant DSO fee holds unchanged |
| `CONF_ROOM_SOURCE_{A,B}_POWER_ENTITY` (`#4493`) | `60.0` (unchanged) | `math.inf` | matches `CONF_POWER_ENTITY` / `CONF_HOUSE_POWER_ENTITY` (`const.py:2011-2012`) |
| `CONF_ROOM_SOURCE_{A,B}_SURFACE_ENTITY` (`#4493`) | `60.0` (unchanged) | `QUIET_STORE_MAX_AGE_MINUTES` (`360.0`) | matches room/tank quiet-store bound (`const.py:328`) |
| `CONF_HEAT_PUMP_{BACKUP_HEATER,DHW_BOOSTER,CAPACITY_LIMITED}_ENTITY` (`#4493`, `D1-k2-C3`) | `30.0` (unchanged) | `math.inf` (subject to `decision: owner` below) | pushed on-change `"on"` flag stays valid until `unavailable`; polling still expires at 30 min |

1. **Future-stamp gate on unbounded/on-change keys (`inputs.py:1211`):** Because `max_age_for` (`inputs.py:311-312`) returns `None` for `math.inf`, `self.enabled and limit is not None and future` bypassed the `#775` future-stamp check whenever `last_reported == last_updated > now` (or `last_reported` is absent and `last_updated > now`) on every `math.inf` on-change key above (plus existing `math.inf` keys). Change `inputs.py:1211` to `self.enabled and future` (dropping `limit is not None and`).
   - Log format (`inputs.py:1212-1215`) uses only `reading.key` and `reading.entity_id`; `reading.quiet` stays `False` on future stamps.
   - Untimestamped stubs (`state_age(...) is None`) still keep `future = False` and pass unchanged.
   - All 7 explicit `UNBOUNDED` production callers (`hybrid_source.py:259`, `fault_hold.py:87`, `disinfection.py:276`, `room_source.py:464,472`, `coordinator.py:5229,5274`) are on-change switches/flags; refusing a timestamp ahead of `now` is strictly consistent with `#775` (`fault_hold.py:92` already clamps `last_changed` with `min(..., now)`), and `tests/features.py:3497-3507` uses a past stamp (`minutes_ago(600, NOW)`).
   - Re-verify/update `tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.1fcdcb9f.json`: its equivalence argument relied on `_age_gate` never returning `stale` when `max_age_minutes=UNBOUNDED`; on a future-stamped state `GUARD_OFF` now diverges (no longer equivalent on that path).
   - `inputs.py:1211` is disjoint from PR #4811's hunks (`:920-970`, `:1245-1425`); no carry is sent to unreceivable PR #4811 (`finding-propagation.md`).
2. **Enumerator suffix widening (`tools/audit/classes/n_staleness.py:90`):** Change `n.endswith("_ENTITY")` to `n.endswith(("_ENTITY", "_SENSOR"))`. Verified at `89df4c1b29`: `CONF_COMPRESSOR_FREQ_SENSOR` (`const.py:1377`) is the sole `CONF_*_SENSOR` constant in `const.py` (66 total `CONF_*_{ENTITY,SENSOR}` names). Without this widening, `table_seams` emits `"compressor_freq_sensor"` and flags it `unknown` (`seams=47 flagged=19` Option A / `22` Option B); with it, Option A yields `seams=47 flagged=18` and Option B `21`.
3. Update `tests/features.py:24860-24880` (`_r10st_same`): remove the 4 room-source keys and (if Option A approved) the 3 electric-heat keys. None of the 5 new keys belong in `_r10st_same`.

### B. Irradiance & fallback trajectory (`#4491`, `#4492`, `#4446`)

1. **`#4491` (from `prework/r12/4491`):** `coordinator.py:3859` annotates `self._solar_radiation: float | None = 0.0`. In `_update_current_state` (`:6612-6624`), whenever `solar.problem != "not_configured" or self._open_meteo is not None`, compute `irradiance = solar.ok_value` (fallback to `self._open_meteo.current_irradiance(dt_util.utcnow())` when `None`), assign `self._solar_radiation = irradiance`, and set `state.solar_radiation = 0.0 if irradiance is None else irradiance` (so `is_sunlit_interval` reads `False` and `_weather_series` receives a `float`). With no source configured, both stay `0.0`. In `_build_data_dict` (`:7717-7720`), `"solar_heat_gain"` is `None if self._solar_radiation is None else self._thermal_model.compute_solar_gain(self._solar_radiation)`. `payload.py:851-852` widens both to `float | None`.
2. **`#4492` (from `prework/r12/4492`):** `_fabricated_forecast(state)` (`coordinator.py:3160-3185`) drops the `5.0` fallback and returns `[r for r in rows if r["temperature"] is not None]` (absurd/missing/unparseable temperature yields `[]`, while absurd wind still drops to `None`). In `_fetch_weather_forecast` (`:6925`), set `self._solar_radiation_forecast = [0.0] * len(self._weather_forecast)` so length invariant holds when empty. Update docstring at `:3161-3173` and `:6868-6870`. Update `tests/features.py:1032-1043` (`D1-s2-02` check currently asserts `len(_np_fab_t) == 48 and {r["temperature"] for r in _np_fab_t} == {5.0}` — update to assert `_np_fab_t == []` while absurd wind and healthy rows stay `48`).
3. **`#4446` merged into `#4492`:** In `_weather_series`'s no-forecast branch (`coordinator.py:7125-7134`), replace `[self._solar_radiation] * n_steps` with:
   ```python
   cur_solar = getattr(self, "_ctx", self)._current_state.solar_radiation
   solar_steps = [] if n_steps <= 0 else [cur_solar] + [0.0] * (n_steps - 1)
   ```
   Step 0 carries the live measured reading (or `0.0` if lost per `#4491`); steps `1..n_steps-1` (including night steps) carry `0.0`. Align `docs/configuration.md:87` with `strings.json:249,283,1599` (remove "stands in for the whole horizon"; state that the sensor supplies only the current step when no forecast is available, and later steps are `0` until a forecast arrives). Leave `strings.json` and `translations/*.json` unchanged.

### C. Price entities & grid-fee missing contract (`#4495`, `#4487`)

1. **One reader helper (`coordinator.py:2924-2932`):**
   ```python
   def _entity_price(
       hass: HomeAssistant, config: Mapping[str, Any] | EntryConfig, key: str,
       *, reader: InputReader | None = None,
   ) -> float | None:
       ec = config if isinstance(config, EntryConfig) else EntryConfig.from_mapping(config)
       r = reader if reader is not None else entry_reader(hass, ec, now=dt_util.utcnow)
       reading = r.read(key)
       return None if not reading.ok or reading.value is None else price_per_kwh(reading.value, reading.unit)
   ```
   No `.ok_value` token is added to `coordinator.py`, keeping `tests/features_inputs.py:2173-2177` (`_OV_LINES`) unaffected; `EntryConfig.from_mapping` keeps `tests/features.py:64294` working.
2. **`#4495`:** `_pv_export_price` (`coordinator.py:9542-9549`) calls `_entity_price(self.hass, ctx._config, CONF_PV_EXPORT_PRICE_ENTITY)` when configured, falling back to `self.effective_config.pv_export_price` on `None` (missing, unavailable, stale, or non-numeric).
3. **`#4487` (aligned to `ADR-R12-002` — missing, never held or fabricated `0.0`):**
   - Explicitly import `MODE_ENTITY` from `.grid_fee` in `coordinator.py:315-320`.
   - In `_update_current_state` (before `:6705`), when `self._grid_fee_schedule().mode == MODE_ENTITY` (`grid_fee.py:97`), call `reader.read(CONF_GRID_FEE_ENTITY)` so the slot appears in `_input_health` and `_input_returns.arm(reader.health)`.
   - `_current_grid_fee(self, when: datetime) -> float | None` (`coordinator.py:7486-7490`): in `MODE_ENTITY`, if `_grid_fee_entity_value(...)` is `None`, return `None` (do **not** call `schedule.current_fee`, which coerces `None -> 0.0`). In `MODE_NONE` / `MODE_RULES`, unchanged (`float`).
   - `_get_current_price` (`:7382`): `return None if spot is None or (fee := self._current_grid_fee(dt_util.now())) is None else spot + fee`.
   - `_grid_view` (`:7910`): `"current_grid_fee": None if fee is None else round(fee, 4)`; `payload.py:962` widens `current_grid_fee: float | None`.
   - `pending["grid_fee"]` (`:9870`): stores `float | None`.
   - `_accumulate_energy` (`:10107, 10129-10130`): `fee = finite_float(pending.get("grid_fee"), float("nan"))`; guard `if np.isfinite(fee) and fee != 0.0:` before `self._ledger.add(when, "grid_fee", kwh=energy, sek=energy * fee)` (matching `#2229`'s spot-price contract; `ledger.py:386` also refuses non-finite `sek`). `self._energy_totals` still records `kwh`; `dhw`/`space` and `*_cost` skip booking when `price is None`.
   - **`ledger.py:436` (`observe_spot_and_settle_savings`):** Replace `finite_float(pending.get("grid_fee"), 0.0)` with:
     ```python
     fee_per_kwh = finite_float(pending["grid_fee"], float("nan")) if "grid_fee" in pending else 0.0
     ```
     When `"grid_fee"` is explicitly `None` (or non-finite), `spot + fee_per_kwh` is `NaN`, so `add_savings_settlement` (`ledger.py:478`) returns `False` — booking no `savings_*` lines, no `_book_fuel`, no `FUEL_BASIS_META`/`HYBRID_FUEL_BASIS_META`, and passing `primary_settled=False` to `scenario_savings.maybe_book_interval` (`coordinator.py:10066`). Legacy unit-test dicts that omit `"grid_fee"` (e.g. `tests/features.py:48258-49378`) keep `0.0`. Update the comment at `ledger.py:430-431` (explicit `None` refuses booking; absent key defaults to `0.0`).
   - **`scenario_savings.py:303` (`book_interval`):** Directly after `if scen_price is None: return` (`:301-302`) and **before** lines `:304-311` (including `SCENARIO_HOURS_META` at `:311`):
     ```python
     fee = c.finite_float(pending["grid_fee"]) if "grid_fee" in pending else 0.0
     if fee is None:
         return
     total_rate = scen_price + fee
     ```
     Matches `scen_price is None` symmetry: `SCENARIO_ELIGIBLE_HOURS_META` (`:300`) records the eligible hour when called directly with `primary_settled=True`, while no scenario line and no `SCENARIO_HOURS_META` (`:311`) are booked when `"grid_fee"` is explicitly `None` (or non-finite). Legacy dicts omitting `"grid_fee"` keep `0.0`.
   - `_fee_series` (`coordinator.py:7406-7412`) stays finite via `GridFeeSchedule.fee_vector` / `current_fee` (`grid_fee.py:343`) so `prices + self._fee_series(...)` (`:7085`) never injects `NaN` into the optimizer (`tests/features.py:18243,18247` stays green); note `_audit_grid_fee` (`:7411`) also runs on that path (recorded in `#4754` sweep below).
   - **Contract note vs finder `--perturb`:** `fee_unavailable.py --perturb` held the last finite fee (`0.8000` / `0.4000`). `ADR-R12-002` rejects holding an unmeasured value: unavailable/unknown/stale reports missing (`current_grid_fee is None`, no `grid_fee`/`savings_*`/`scenario_*` line booked, `price is None`, `InputHealth` records the slot).

### D. Frequency & meter reads (`#4488`, `#4490`)

0. **Weak-referenceable standalone shim (`inputs.py`, above `entry_reader` at `:1084`):** Define a small cycle-free shim owned once by `inputs.py` (disjoint from PR #4811 hunks `:920-970`, `:1245-1425`; leaves `inputs.py:357` and `log_latch.py:52` unchanged):
   ```python
   class _StatesView:
       __slots__ = ("get",)
       def __init__(self, get: Callable[[str], Any]) -> None:
           self.get = get

   class StateLookupHass:
       """Weak-referenceable ``hass`` shim holding only ``.states.get``."""
       __slots__ = ("states", "__weakref__")
       def __init__(self, get_state: Callable[[str], Any]) -> None:
           self.states = _StatesView(get_state)
   ```
   `types.SimpleNamespace` is not weak-referenceable in CPython and raises `TypeError` at `_POLLING_SOURCES.setdefault(owner, set())` (`inputs.py:357`) and `_HELD_CONDITIONS.setdefault(owner, {})` (`log_latch.py:52`). `StateLookupHass` supplies `__weakref__` and keeps `.states` in a separate `_StatesView` so no reference cycle delays weakref eviction.
1. **`freq_control.resolve_reading` (`freq_control.py:85-125`):** Add keyword-only `*, reader: InputReader | None = None`; import `InputReader`, `StateLookupHass` from `.inputs` and `CONF_COMPRESSOR_FREQ_ENTITY`, `CONF_COMPRESSOR_FREQ_SENSOR` from `.const` (`.const` imports `3 -> 5`; `inputs.py` is HA-free and reaches neither `freq_control` nor `quiet_windows`). Build `r = reader if reader is not None else InputReader(StateLookupHass(get_state), {CONF_COMPRESSOR_FREQ_ENTITY: number_id, CONF_COMPRESSOR_FREQ_SENSOR: sensor_id})`.
   - Number entity (if `number_id`): fetch range from `get_state(number_id)` (preserving `min`/`max` attributes even when stale; if state is `None`, return `(None, 0.0, 0.0, source)`, matching `tests/features.py:27767`).
   - Sensor entity (if `sensor_id`): `sr = r.read(CONF_COMPRESSOR_FREQ_SENSOR, entity_id=sensor_id)`; return `(sr.value if sr.ok else None, hz_min, hz_max, source)`.
   - Otherwise (number only): `nr = r.read(CONF_COMPRESSOR_FREQ_ENTITY, entity_id=number_id)`; return `(nr.value if nr.ok else None, hz_min, hz_max, source)`.
   - `coordinator.py:10475-10485` (`_freq_entity_reading`) passes `reader=entry_reader(self.hass, cfg, now=dt_util.utcnow)`. Dead polling and future-stamped readings (including on-change `math.inf` keys after `:1211` fix) yield `None`.
2. **`quiet_windows.py` (`:365-375`, `:391-425`, `:427-456`, `:458-510`, `:513-539`):** Add optional keyword-only `*, reader: InputReader | None = None` to **all five** functions: `_power_entity_kw`, `measured_ceiling_kw`, `silent_cap_kw`, `compose`, and `compose_with_silent`.
   - `_power_entity_kw(power_id, get_state, *, reader=None)`: builds `r = reader if reader is not None else InputReader(StateLookupHass(get_state), {CONF_POWER_ENTITY: power_id})` and returns `r.read_state_power_kw(CONF_POWER_ENTITY, entity_id=power_id, sign="positive")`. Direct callers (`tests/features.py:37048`, `tests/manual_plan.py:802-825`) therefore pass through `InputReader` as well.
   - `measured_ceiling_kw(..., *, reader=None)`: builds `r = reader if reader is not None else entry_reader(StateLookupHass(get_state), EntryConfig.from_mapping(config))`, routes power through `_power_entity_kw(power_id, get_state, reader=r)`, and passes `reader=r` to `freq_control.resolve_reading` (imports `InputReader`, `entry_reader`, `StateLookupHass` from `.inputs` and `EntryConfig` from `.entry_config`; `.const` imports stay `14`).
   - `silent_cap_kw(..., *, reader=None)`: forwards `reader=reader` to `measured_ceiling_kw`.
   - `compose(..., *, optimizer_active=True, reader=None)`: forwards `reader=reader` to `silent_cap_kw` (`:500`).
   - `compose_with_silent(..., *, optimizer_active=True, reader=None)`: forwards `reader=reader` to `compose` (`:536`).
   - `coordinator.py:6237-6240` hoists `reader` to share between `hybrid_source.forecast` and `compose_with_silent`; `coordinator.py:11017-11024` shares `reader` in the scratch solve.
   - **Standalone `_POLLING_SOURCES` & `_HELD_CONDITIONS` limitation:** When `reader is None`, `_power_entity_kw`, `measured_ceiling_kw`, `silent_cap_kw`, `compose`, `compose_with_silent`, and `freq_control.resolve_reading` create a fresh `StateLookupHass(get_state)` per call. Because `StateLookupHass` is weak-referenceable without a reference cycle, both `_POLLING_SOURCES` (`inputs.py:325`, `:357`) and `_HELD_CONDITIONS` (`log_latch.py:25`, `:52`) accept it without raising and evict the entry as soon as the call returns. Each standalone call therefore gets a fresh key and drops both polling history and log-latch transition state across calls (a state whose single snapshot has `last_reported > last_updated` is still detected as polling, but a subsequent value-changing write with `last_reported == last_updated` loses the prior evidence). All `coordinator.py` and `running_signal.py` call sites pass a `reader` bound to the real `hass`, where history persists.
   - Untimestamped stubs (`tests/config_flow_steps.py:9724`, `tests/manual_plan.py:802-835`, `tests/features.py:37038-37054`) pass `InputReader`'s age gate unchanged (`inputs.py:1202-1204`), including `log_held(self.hass, ..., False)` at `log_latch.py:52` because `StateLookupHass` is weak-referenceable.
3. **`running_signal.py:79-98`:** `source()` already has `hass`, `cfg`, and `dt_util` (`:41`). Inside `reader()`, build `r = entry_reader(hass, cfg, now=dt_util.utcnow)`, pass `reader=r` to `resolve_reading` (when `sensor`), and call `r.read_state_power_kw(CONF_POWER_ENTITY, entity_id=meter, sign="clamp")` (when `meter`).

### E. DHW inlet probe & external-heat reader (`#4563`, `#4494`)

1. **`#4563`:** Delete `DHW_INLET_MAX_AGE_MINUTES` (`coordinator.py:1660`). Change `_dhw_inlet_c(hass: HomeAssistant, entity_id: Any, *, reader: InputReader | None = None) -> float | None` (`coordinator.py:2986-2999`) to:
   ```python
   if not entity_id:
       return None
   r = reader if reader is not None else entry_reader(hass, EntryConfig.from_mapping({}), now=dt_util.utcnow)
   reading = r.read(CONF_DHW_INLET_ENTITY, entity_id=entity_id)
   return reading.value if reading.ok else None
   ```
   The `if not entity_id: return None` guard prevents a `None` `entity_id` from falling through `inputs.py:1158` to `reader.config.get(CONF_DHW_INLET_ENTITY)`. `_live_sensor_fields` (`:3002-3011`) reuses one `reader` for both `CONF_DHW_INLET_ENTITY` and `CONF_BUFFER_ROOM_TEMP_ENTITY`. Zero `age_of(`/`state_age(`/`max_age_minutes =` calls remain outside `inputs.py` (enumerating grep drops `1 -> 0`). Update `tests/guard_pins.py:6006,6013` to read `const.INPUT_MAX_AGE_MINUTES[const.CONF_DHW_INLET_ENTITY]` and supply `last_reported` on the polling-expiry pin. `tests/finite_boundary.py:3038-3044` (`-5.0` inclusive) stays green via `DHW_INLET_RANGE_C`.
2. **`#4494`:** Change `_update_external_heat_detection(self, reader: InputReader | None = None) -> None` (`coordinator.py:5245-5279`) to reuse `reader` when supplied (falling back to `entry_reader(...)` for standalone calls in `tests/features_plan.py:1050`, `tests/features_inputs.py:760,2838`, `tests/guard_pins.py:3669`). In `_update_current_state` (`:6703-6715`), call `self._update_external_heat_detection(reader)` **before** `self._input_health = reader.health` and `self._input_returns.arm(reader.health)`. Note this also records `CONF_DHW_DISINFECTION_SWITCH_ENTITY` (`:5273-5274`) and `CONF_EXTERNAL_HEAT_ENTITY` (`:5202`) into `_input_health` / `_input_returns.arm`, and re-reads/overwrites `CONF_DHW_TEMP_ENTITY` and `CONF_BUFFER_TANK_TEMP_ENTITY` (`:5255-5256`, already read at `:6627-6628`); confirm no cycle test expects those extra slots absent.

## 3. Decisions Routed (not guessed)

- **`decision: owner` — `D1-k2-C3` (`#4493`) vs `D14-s2-01` (Round 11) on electric-heat flags (no blocking assumption):**
  - Option A (`#4493` + `ADR-R12-002`): set `CONF_HEAT_PUMP_{BACKUP_HEATER,DHW_BOOSTER,CAPACITY_LIMITED}_ENTITY` to `math.inf` in `INPUT_ON_CHANGE_MAX_AGE_MINUTES`, remove them from `_r10st_same` (`tests/features.py:24874`), narrow `inputs.py:333` `PUSHED_FLAG_KEYS` to `fault`, `defrost`, `online`, update `tests/features_plan.py:961-983` (`len == 3`, assert on-change `ok` and polling `stale`), and give `tests/features.py:35153` `last_reported=minutes_ago(80, _PS_NOW)`. `n_staleness.py` closes at `flagged=18`.
  - Option B (keep `D14-s2-01`): leave those 3 keys at `30.0` in `INPUT_ON_CHANGE_MAX_AGE_MINUTES` and hold them in `class_ratchet.json` (`n_staleness.py` closes at `flagged=21`).
  - (Related policy note: if the owner ever wants spot-only savings booked when `pending["grid_fee"] is None`, that would also be `decision: owner`; this design refuses booking per `ADR-R12-002`.)
- **`decision: orchestrator` — Roster `files` list & PR #4811 ordering:**
  - Add `inputs.py` (unconditionally for `:1211`, plus `:333` if Option A), `ledger.py`, `scenario_savings.py`, `tools/audit/classes/n_staleness.py`, `dev/audit/config/class_ratchet.json`, `tests/guard_pins.py`, `tests/features.py` (and `tests/features_plan.py` if Option A); drop unused `strings.js` typo (only `docs/configuration.md:87` needs editing).
  - Coordinate `inputs.py` and `tests/features_inputs.py` with open PR #4811 (`fix/r12-seam-inputs-guards`, `221809091e`); `inputs.py:1211` does not overlap PR #4811's hunks (`:920-970`, `:1245-1425`).
  - Confirm `#4764`/`#3774` close at `n_staleness.py` `flagged=18` (Option A) or `21` (Option B), held in `class_ratchet.json` per `ADR-R12-029`.

## 4. Alternatives Rejected

1. **Per-source age checks in `freq_control.py`, `quiet_windows.py`, `running_signal.py`, and `_dhw_inlet_c`:** rejected — creates multiple owners for freshness and bypasses `InputHealth`, `staleness_max_age_scale`, `staleness_watchdog_enabled`, `source_polls`, and `n_staleness.py` (`ADR-R12-002`).
2. **Hold last finite grid-fee entity reading per entity (`fee_unavailable.py --perturb`):** rejected — requires a new coordinator cache attribute and runs billing/publication on an unmeasured value (`ADR-R12-002`).
3. **Keep `5.0 °C` fallback in `_fabricated_forecast` behind a repair issue:** rejected — plans a 48 h horizon on an invented temperature while `_weather_series` already has the measured outdoor-temperature path (`ADR-R12-002`).
4. **Add a second `now=` clock parameter alongside `reader=` on `quiet_windows.py`:** rejected — `reader` already carries `now`, `enabled`, `scale`, and `hass` (for `_POLLING_SOURCES`); a separate `now=` would leave `_POLLING_SOURCES` broken on standalone calls and still would not make unmodified `D/meter_age_bypass.py:51` pass after `2026-12-10`.
5. **Carry `inputs.py:1211` to `R12-SEAM-inputs-guards`:** rejected — PR #4811 is open/frozen and unreceivable under `finding-propagation.md`; fixing `:1211` here closes the gap for every `math.inf` on-change key introduced by this group.
6. **Keep `DHW_INLET_MAX_AGE_MINUTES = INPUT_MAX_AGE_MINUTES[...]` alias in `coordinator.py`:** rejected — `n_staleness.py:67-69` flags any non-literal `*_MAX_AGE_MINUTES` module constant as `unknown`.

## 5. Sibling-Site Enumeration (verified at `89df4c1b29`)

Commands run against `custom_components/heatpump_optimizer/*.py`:
- `age_of(|state_age(|state_stamp(|max_age_minutes *= *[^U]` (excluding `inputs.py`): 1 site — `coordinator.py:2995` (`_dhw_inlet_c`, **in scope `#4563`**).
- `state_power_kw(`: 4 sites — `inputs.py:1378` (owner), `coordinator.py:9556` (already uses `read_state_power_kw`), `quiet_windows.py:375` + `running_signal.py:93` (**in scope `#4490`**), `coordinator.py:8559` (state-change event `new_state`, out of scope).
- `_power_entity_kw`: `quiet_windows.py:365,410`, `tests/features.py:37048`, `tests/manual_plan.py:802,809,818` (**all gated via `_power_entity_kw(..., reader=r)`**).
- `_freq_entity_reading|resolve_reading`: `coordinator.py:10479` (callers `:10525`, `:10584`, `:10620`), `quiet_windows.py:413`, `running_signal.py:92` (**all 3 in scope `#4488`, `#4490`**).
- `compose_with_silent|\.compose(` (`quiet_windows`): `quiet_windows.py:458,513,536`, `coordinator.py:6240,11017` (**all in scope `#4490`**).
- `pending\.get\("grid_fee"\)|pending\["grid_fee"\]`: 3 sites — `coordinator.py:10107`, `ledger.py:436`, `scenario_savings.py:303` (**all 3 in scope `#4487`**). (`"grid_fee"` elsewhere in the package is `scenario_offer.py:567`, `scenario_savings.py:479` historical hourly replay, `coordinator.py:2947,9870,10130,10159`, `ledger.py:50,545`.)
- `_entity_price|_grid_fee_entity_value|_pv_export_price`: `coordinator.py:2924,2929,6173,7408,7489,9542` (**all in scope `#4487`, `#4495`**).
- `UNBOUNDED` callers (for `inputs.py:1211`): `hybrid_source.py:259`, `fault_hold.py:87`, `disinfection.py:276`, `room_source.py:464,472`, `coordinator.py:5229,5274` (all on-change flags/switches; future stamps refused per `#775`).
- `CONF_*_SENSOR` in `const.py`: 1 site — `const.py:1377` (`CONF_COMPRESSOR_FREQ_SENSOR`, **matched by `n_staleness.py:90` widening**).
- `_solar_radiation\b`: `coordinator.py:3859,6615,6622,7132,7717,7719` (**all in scope `#4491`, `#4446`**).
- `_fabricated_forecast`: `coordinator.py:3160,6924` (**in scope `#4492`**).
- `entry_reader(` in `coordinator.py`: `:5252` (**in scope `#4494`**), `:6237` (hoisted for `:6240`), `:6549` (cycle reader), `:11024` (hoisted for `:11017`), `:3009` (shared with `#4563`); `:8054,8931,9556,9570,9885` are on-demand reads outside `_update_current_state`'s watch arm (out of scope).

## 6. Exact Edits Planned

| File | Changes |
|---|---|
| `custom_components/heatpump_optimizer/const.py` | Add `DHW_INLET_RANGE_C`, 5 keys in `INPUT_MAX_AGE_MINUTES` / `INPUT_ON_CHANGE_MAX_AGE_MINUTES`, `CONF_DHW_INLET_ENTITY` in `INPUT_PLAUSIBLE_RANGE_C`; update 4 room-source keys (and 3 electric-heat keys if Option A) in `INPUT_ON_CHANGE_MAX_AGE_MINUTES`. |
| `custom_components/heatpump_optimizer/inputs.py` | Above `:1084`: add `_StatesView` and `StateLookupHass` (weak-referenceable `.states.get` shim; leaves `:357` and `log_latch.py:52` unchanged). `:1211`: change `self.enabled and limit is not None and future` to `self.enabled and future`. (`:333`: narrow `PUSHED_FLAG_KEYS` to `fault`, `defrost`, `online` only if Option A.) |
| `custom_components/heatpump_optimizer/coordinator.py` | Import `MODE_ENTITY` from `.grid_fee` (`:315-320`); `prework/r12/4491` (`_solar_radiation: float | None`, clear-on-loss, `solar_heat_gain`); `prework/r12/4492` (`_fabricated_forecast` returns `[]`, `[0.0] * len(...)`); `#4446` step-0-only solar in `_weather_series`; delete `DHW_INLET_MAX_AGE_MINUTES`; `_dhw_inlet_c` (`:2986-2999`) guards `if not entity_id: return None` and routes via `InputReader`; route `_entity_price`, `_grid_fee_entity_value`, `_pv_export_price` via `InputReader`; read `CONF_GRID_FEE_ENTITY` in `_update_current_state` when `mode == MODE_ENTITY`; `_current_grid_fee` -> `float | None`, `_get_current_price` / `_grid_view` / `_accumulate_energy` (`:10107,10129`) refuse `None`/`NaN`; `_freq_entity_reading` passes `reader`; hoist `reader` for `compose_with_silent` (`:6240`, `:11017`); `_update_external_heat_detection(reader=None)` called before `_input_health` and `_input_returns.arm` (`:6705`). |
| `custom_components/heatpump_optimizer/ledger.py` | `:436`: distinguish absent `"grid_fee"` (`0.0`) from explicit `None`/non-finite (`float("nan")`, refusing settlement at `:478` and returning `settled=False`); update `:430-431` comment. |
| `custom_components/heatpump_optimizer/scenario_savings.py` | `:303`: right after `if scen_price is None: return` (before `:304-311` / `SCENARIO_HOURS_META`), distinguish absent `"grid_fee"` (`0.0`) from explicit `None`/non-finite (`return`). |
| `custom_components/heatpump_optimizer/payload.py` | `ThermalView.solar_radiation: float | None`, `ThermalView.solar_heat_gain: float | None`, `GridView.current_grid_fee: float | None`. |
| `custom_components/heatpump_optimizer/freq_control.py` | Import `InputReader`, `StateLookupHass` from `.inputs` and `CONF_COMPRESSOR_FREQ_ENTITY`, `CONF_COMPRESSOR_FREQ_SENSOR` from `.const`; `resolve_reading(..., *, reader: InputReader | None = None)` uses `StateLookupHass(get_state)` when `reader is None` and gates value via `InputReader.read` while preserving number entity range attributes. |
| `custom_components/heatpump_optimizer/quiet_windows.py` | Import `InputReader`, `entry_reader`, `StateLookupHass` from `.inputs` and `EntryConfig` from `.entry_config`; optional `*, reader: InputReader | None = None` on `_power_entity_kw`, `measured_ceiling_kw`, `silent_cap_kw`, `compose`, and `compose_with_silent` using `StateLookupHass(get_state)` when `reader is None`; `measured_ceiling_kw` routes power through `_power_entity_kw(..., reader=r)` and freq through `resolve_reading(..., reader=r)`; `compose_with_silent` forwards `reader` through `compose` to `silent_cap_kw`. |
| `custom_components/heatpump_optimizer/running_signal.py` | `source()`'s `reader()` constructs `entry_reader(hass, cfg, now=dt_util.utcnow)` and routes freq and power through it. |
| `docs/configuration.md` | `:87`: state solar sensor fills only step 0 when no forecast is available; later steps carry `0`. |
| `tests/features_inputs.py` | Add `CONF_SOLAR_RADIATION_ENTITY` to `_OV_KEYS` and `solar` to `_OV_LINES` regex; checks for `#4491`, `#4488`, `#4490` (with explicit `now=lambda: NOW`), `#4495`, `#4487` (incl. `ledger.py` & `scenario_savings.py` explicit `None` vs absent `"grid_fee"`), `#4563`, `#4493`, `#4494`, and `inputs.py:1211` future-stamp refusal on `math.inf` on-change (`last_reported == last_updated > now`) and `UNBOUNDED`. |
| `tests/features_cycle.py` | Add `#4492` + `#4446` checks (empty forecast fabricates nothing, step 0 only carries live solar reading, night steps are `0.0`). |
| `tests/features.py` | Update `D1-s2-02` (`:1032-1043`) for `_fabricated_forecast` returning `[]`; update `_r10st_same` (`:24860-24880`); update `:35153` to polling state if Option A. |
| `tests/features_plan.py` | If Option A, update `D14-s2-01` check (`:961-983`). |
| `tests/guard_pins.py` | `:6006, 6013`: read `const.INPUT_MAX_AGE_MINUTES[const.CONF_DHW_INLET_ENTITY]` and supply `last_reported` on the polling-expiry pin. |
| `tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.1fcdcb9f.json` | Re-verify/update triage record after `inputs.py:1211` drops `limit is not None`. |
| `tools/audit/classes/n_staleness.py` & `dev/audit/config/class_ratchet.json` | Widen `:90` to `n.endswith(("_ENTITY", "_SENSOR"))`; add `QUIET` entries for 4 room-source keys and 5 new keys (`CONF_ROOM_SOURCE_{A,B}_SURFACE_ENTITY: 360.0`, rest `INF`); lower `N-staleness` `count` from `25` to `18` (Option A) or `21` (Option B). |

## 7. Evidence, Mutation Proofs & Null Controls

| Issue | Finder harness (`r12pre/find/*`) | Failing test / file | Null control | Mutation proof target |
|---|---|---|---|---|
| `#4491` | `D1-k2`: `E/solar_holdover.py` | `tests/features_inputs.py` | live `650 -> 650`; Open-Meteo `80 -> 80`; none `0.0/0.0` | `coordinator.py` solar clear, `:7132`, `payload.py:851-852` |
| `#4492` | `D1-k2`: `E/weather_fabricated_default.py` | `tests/features_cycle.py`, `tests/features.py:1032-1043` | available `-8.0 °C` still fabricates 48 rows | `coordinator.py:3185`, `:6925` |
| `#4446` | `D17-k2`: `k2/a_solar_sensor_horizon.py` | `tests/features_cycle.py` | forecast present `0` night steps; sensor unset `0` | `coordinator.py:7132` (`[cur_solar] * n_steps` revert) |
| `#4487` | `D1-k2`: `C/fee_unavailable.py` | `tests/features_inputs.py` | live `0.40 SEK/kWh` books `0.8000`, publishes `0.4000`; `mode=rules` and absent `"grid_fee"` unchanged | `_current_grid_fee`, `_accumulate_energy`, `ledger.py:436`, `scenario_savings.py:303` |
| `#4495` | `D1-k2`: `E/export_price_age.py` | `tests/features_inputs.py` | fresh (1 min) uses live `0.83`; `unavailable` uses static `0.10` | `_entity_price` `not reading.ok` guard |
| `#4488` | `D1-k2`: `C/freq_stale.py` | `tests/features_inputs.py` | live polled (1 min) folds `1`, reports `1`, latch `0` | `freq_control.resolve_reading` `sr.ok`/`nr.ok` + `inputs.py:1211` |
| `#4490` | `D1-k2`: `D/meter_age_bypass.py` (**contract below**) | `tests/features_inputs.py` | fresh meter (2 min) delivers `3.0 kW` cap & class | `quiet_windows._power_entity_kw`, `compose`, `running_signal.source` |
| `#4563` | `D14-k2`: `nstale_dhw_inlet.py` | `tests/features_inputs.py`, `tests/guard_pins.py` | polling silent 25/36/72 h refused `3/3`; 2 h kept | `_dhw_inlet_c` `if not entity_id` + `reading.ok` + `const.py` `math.inf` |
| `#4493` | `D1-k2`: `E/room_source_power_onchange.py` (+ `C/flag_held_on.py`) | `tests/features_inputs.py`, `tests/features.py` | polling re-report: `0` unknown/frozen; polling flags expire 30 min | `const.py` `INPUT_ON_CHANGE_MAX_AGE_MINUTES` + `inputs.py:1211` |
| `#4494` | `D1-k2`: `E/return_watch_scope.py` | `tests/features_inputs.py` | `CONF_SOLAR_RADIATION_ENTITY` watched/flagged `1` before and after | `_update_current_state` call order before `arm(reader.health)` |

- **Verification contract for `r12pre/find/D1-k2: harnesses/dev/audit/rounds/round12pre/D1-k2/D/meter_age_bypass.py` (post-`2026-12-10`):**
  Line `:30` hardcodes `NOW = 2026-12-10` and line `:51` calls `quiet_windows.silent_cap_kw(cfg, hass.states.get, P_MAX)` without a `reader`. Because `quiet_windows.py` stays HA-free, `InputReader._utcnow()` (`inputs.py:1126`) reads real UTC (`datetime.now(UTC)`), failing even the 2 min fresh-meter null control on any run after `2026-12-10`. Fixer and fix-reviewer verify `#4490` as follows:
  1. **Primary (production path):** drive the `quiet_windows` arm (`180 min` stale and `2 min` fresh polling states) through `coordinator.py`'s solve-record path (which supplies `reader=entry_reader(self.hass, ctx._config, now=dt_util.utcnow)` to `quiet_windows.compose_with_silent`), asserting `stale` drops the measured ceiling (`stale_seams_delivering=0`) and `fresh` preserves `3.0 kW` (`fresh_seams_delivering=2`).
  2. **Standalone harness arm:** in a scratch run of `D/meter_age_bypass.py`, inject `reader=InputReader(hass, cfg, now=dt_util.utcnow)` at `:51` (leaving `running_signal.source` unmodified since `running_signal.py` already passes `now=dt_util.utcnow`), and optionally run an unmodified copy with `NOW` rebased to `datetime.now(timezone.utc)` (`meter_age_bypass.py:22` imports `timezone`, not `UTC`) to verify the `reader=None` default path. Record both outputs in the PR body.
- **Goldens:** none expected to drift (`coord_grid_fee.json` uses `grid_fee_mode: "rules"`, all other `coord_*.json` use `none`/unconfigured solar/freq). Confirm with `GOLDEN_MODE=drift`.

## 8. Notes for the Fixer & Carried Items

- `tests/features.py:1032-1043`: update `D1-s2-02` for `_fabricated_forecast` returning `[]`. Carry: R12-SEAM-inputs-freshness (item fab-forecast-test)
- `custom_components/heatpump_optimizer/coordinator.py:315-320`: import `MODE_ENTITY` explicitly from `.grid_fee`. Carry: R12-SEAM-inputs-freshness (item mode-entity-import)
- `custom_components/heatpump_optimizer/coordinator.py:2986-2999`: guard `if not entity_id: return None` in `_dhw_inlet_c` before calling `r.read`. Carry: R12-SEAM-inputs-freshness (item dhw-inlet-none-guard)
- `custom_components/heatpump_optimizer/coordinator.py:5245-5279,6705`: confirm no cycle test expects `CONF_DHW_DISINFECTION_SWITCH_ENTITY` or `CONF_EXTERNAL_HEAT_ENTITY` absent from `_input_health` / `_input_returns.arm`, or objects to re-reading `CONF_DHW_TEMP_ENTITY` / `CONF_BUFFER_TANK_TEMP_ENTITY`. Carry: R12-SEAM-inputs-freshness (item ext-heat-health-slots)
- `custom_components/heatpump_optimizer/coordinator.py:7408` / `grid_fee.py:343`: note in PR body under `#4754` / `N12-fabricated-fallback` sweep that `_fee_series` stays finite to avoid `NaN` at `:7085` and runs `_audit_grid_fee` (`:7411`). Carry: R12-SEAM-inputs-freshness (item fee-series-finite-note)
- `custom_components/heatpump_optimizer/sensor.py:875`: `SolarIrradianceSensor.extra_state_attributes` coerces `solar_heat_gain=None` to `0.0`; already handed to `R12-SEAM-entity-metadata` (owns `sensor.py`, no open PR yet). Carry: R12-SEAM-entity-metadata (item sensor-solar-gain-attr)
- `custom_components/heatpump_optimizer/coordinator.py:6573-6577`: `floor_return` writes `self._floor_return_temp` with no `else:` branch. Carry: dismissed: outside #4491 pyranometer scope, audit separately in D1 (item floor-return-hold)
- `tools/audit/classes/n_staleness.py:44`: optionally drop obsolete `"DHW_INLET_MAX_AGE_MINUTES": 720.0` from `QUIET` after deleting `coordinator.py:1660`. Carry: dismissed: harmless dead key after coordinator constant removal (item quiet-old-dhw-key)
- `harnesses/dev/audit/rounds/round12pre/D1-k2/D/meter_age_bypass.py:22,30`: imports `timezone`, not `UTC`; use `datetime.now(timezone.utc)` for the optional rebased-`NOW` scratch run. Carry: R12-SEAM-inputs-freshness (item meter-bypass-tz)
- `tests/doc_claims.py:5205-5206`: checks `"spot=spot + fee_per_kwh"` in `MonthlyLedger.observe_spot_and_settle_savings`; keep `ledger.py:439` unchanged as planned. Carry: dismissed: preserved by proposed edit at ledger.py:436 (item ledger-doc-claim)
- **Prework cleanup (`ADR-R12-020`):** delete `PREWORK.md` from `prework/r12/4491` before opening the PR; record improved `structure.py` rows in the commit message via `python3 tests/structure.py --record`.
- **Hot-file order (`origin/plan/r12` `PLAN.md`):** `const.py` (`dead-state -> structure-counters -> inputs-freshness -> modes`), `tests/features_inputs.py` (`inputs-guards -> store -> inputs-freshness -> learners-dhw -> modes`). Re-read PR #4811's merged diff on `inputs.py` if it lands first.

## 9. Architecture Score & Structural Budgets

- **Zero `tests/structure_budgets.json` raises.**
- `prework/r12/4491` alone improved `class_excess_loc` (`16409->16407`), `max_class_loc` (`7439->7437`), `module_excess_loc` (`21492->21490`), `seam_cut_total` (`416->414`), and `archscore` `dS +0.0034` (`coord_footprint 2518->2512`).
- Remaining edits keep `coordinator_attrs` (`132`), `coordinator_multiassigned_attrs` (`99`), `const_modules_over_50` (`4`: `quiet_windows` stays `14`, `freq_control` `3->5`, `coordinator` `98`), `import_cycle_modules` (`0`: `inputs.py` is HA-free and reaches none of `freq_control`, `quiet_windows`, `ledger`, `scenario_savings`), `module_excess_loc` (`inputs.py` `1625 -> ~1636`, `freq_control.py` `368`, `quiet_windows.py` `707`, all below `MODULE_LOC_LIMIT = 2000`), `duplication_copies` (`3`: `StateLookupHass` lives once in `inputs.py`), and `untyped_payload_keys` non-worsening. Fixer runs `tools/audit/archscore/score.py --diff <BASE>` and `python3 tests/structure.py` before handoff.

## 10. Class Roll-up Closure Criteria (`ADR-R12-029`)

- **`#4764` (`R12-N-staleness`, members `#4493`, `#4563`) and `#3774` (`N-staleness`):**
  - Enumerator: `tools/audit/classes/n_staleness.py` with `:90` widened to `n.endswith(("_ENTITY", "_SENSOR"))` (`--controls` verified: `null=0`, `perturb=1`).
  - At `89df4c1b29`, `RESULT seams=43 flagged=25` (`class_ratchet.json` `count: 25`, `measured_at: 99eb4ec1c3`).
  - Simulated post-fix: `seams=47` (`-1` `DHW_INLET_MAX_AGE_MINUTES`, `+5` new keys), **`flagged=18` under Option A** (`-4` room-source, `-3` electric-heat flags) or **`21` under Option B** (verified via simulation at `89df4c1b29`: without `:90` widening, `"compressor_freq_sensor"` stays flagged as `unknown`, giving `19`/`22`).
  - Remaining 18 entries held in `class_ratchet.json` with cited reasons: 6 intentional fails-safe (`SOLAR_RADIATION`, `PV_PRODUCTION`, `VALVE_OUTLET_TEMP`, `WOOD_TANK_TOP`, `WOOD_TANK_BOTTOM`, `EXTERNAL_HEAT` number-only), 3 `PUSHED_FLAG_KEYS` (`FAULT`, `DEFROST`, `ONLINE`), 1 `MODE_LAST_GOOD_MAX_AGE_MINUTES`, and 8 pre-existing `quiet=unknown` keys outside this group (`BUFFER_ROOM_TEMP`, `pv_forecast_entities`, `HEAT_PUMP_DUTY`, `HOUSE_FLOW_METER`, `HOUSE_SUPPLY_TEMP`, `HOUSE_RETURN_TEMP`, `COP`, `HYBRID_SOURCE_COST`).
  - `#4563` grep (`age_of(|state_age(|state_stamp(|max_age_minutes *= *[^U]` outside `inputs.py`): `0` sites.
- **`#4754` (`R12-N12-fabricated-fallback`, members `#4492`, `#4487`, `#4446`):**
  - No enumerator yet in `tools/audit/classes/`. Closes on member fixes plus package-wide sweep cited in PR body:
    - `grep -rn '_solar_radiation\]' custom_components/heatpump_optimizer/` -> `0` sites.
    - `grep -rn '_fabricated_forecast' custom_components/heatpump_optimizer/` -> `[]` on missing/absurd temperature; no `5.0` literal fallback.
    - `grep -rn 'pending\.get("grid_fee")\|pending\["grid_fee"\]' custom_components/heatpump_optimizer/` -> 3 sites (`coordinator.py:10107`, `ledger.py:436`, `scenario_savings.py:303`); `coordinator.py:10107` defaults to `float("nan")`, `ledger.py:436` and `scenario_savings.py:303` distinguish absent key (`0.0`) from explicit `None`/non-finite (refuse booking before `SCENARIO_HOURS_META` at `:311`), zero sites coerce explicit `None` to `0.0`.
    - `grep -rn 'current_fee(' custom_components/heatpump_optimizer/` -> `_current_grid_fee` (`coordinator.py:7486-7490`) returns `None` when `mode == MODE_ENTITY` and reading is `None`; `_fee_series` (`:7408`) stays finite via `grid_fee.py:343` to keep `:7085` `NaN`-free and runs `_audit_grid_fee` (`:7411`).
