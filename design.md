# Design: `R12-SEAM-inputs-freshness`

- **Base SHA (`origin/main`):** `89df4c1b29d87e25e92ff3b0a435cff51c461535`
- **Plan ref (`origin/plan/r12`):** `dd41518ab807d4b350b464bc223a22786fb45738` (`dev/audit/rounds/round12/plan/PLAN.md`, `ADR-R12-002`, `ADR-R12-020`, `ADR-R12-029`)
- **Prework refs (both based on `346ae68de9`):**
  - `origin/prework/r12/4491` (`1bca86c9e983222e63989fb052e6d04f7bcb365e`, `READY` — starting point per `ADR-R12-020`; delete `PREWORK.md`, record 4 improved structure metrics)
  - `origin/prework/r12/4492` (`b95490fa63043d199eb3170991095f4d9490c62d`, no `STATUS` line — unreviewed delta; core `_fabricated_forecast` / `_solar_radiation_forecast` shape adopted and re-verified at base)
- **Issues (13):** `#4491`, `#4492`, `#4446` (merged into `#4492`), `#4487`, `#4495`, `#4488`, `#4490`, `#4563`, `#4493`, `#4494`; class roll-ups `#4764` (`R12-N-staleness`), `#3774` (`N-staleness`), `#4754` (`R12-N12-fabricated-fallback`).
- **Size:** L. **Roster `after`:** `[]`. **Downstream `after`:** `R12-NZONE-CYCLE-SURFACE`, `R12-CLASS-CLOSE-PRODUCT`.

## 1. Owning Seam & Boundaries

Single owner per `ADR-R12-002` and `tests/seam_map.json`:

- **Age gate & health owner:** `custom_components/heatpump_optimizer/inputs.py` (`InputReader`, `entry_reader`, `age_limit_for`, `InputReturnWatch`). Every live read passes `InputReader`'s age, on-change, future-stamp, unit, and plausibility gates; no module ages a state outside it.
- **Age & plausibility table owner:** `custom_components/heatpump_optimizer/const.py` (`INPUT_MAX_AGE_MINUTES`, `INPUT_ON_CHANGE_MAX_AGE_MINUTES`, `INPUT_PLAUSIBLE_RANGE_C`).
- **Cycle orchestration, publication & settlement:** `custom_components/heatpump_optimizer/coordinator.py` (passes one `reader` to `_update_external_heat_detection` before storing `_input_health` and arming `_input_returns`; publishes `None` when a configured irradiance or grid-fee entity yields no reading; never fabricates a fallback trajectory or `0.0` money figure).
- **Pure callers delegating to `InputReader`:** `freq_control.py` (`resolve_reading`), `quiet_windows.py` (`_power_entity_kw`, `measured_ceiling_kw`, `compose_with_silent`), `running_signal.py` (`source`). `freq_control.py` and `quiet_windows.py` stay Home-Assistant-free (no `dt_util` import); callers pass `reader` (with `now=dt_util.utcnow`).
- **Schema:** `custom_components/heatpump_optimizer/payload.py` (`ThermalView.solar_radiation`, `ThermalView.solar_heat_gain`, `GridView.current_grid_fee` become `float | None`).
- **No `tests/seam_map.json` change:** no methods are added to or removed from `HeatPumpOptimizerCoordinator`. No new `self._*` attribute is added (`coordinator_attrs` stays 132).

```mermaid
sequenceDiagram
    participant C as coordinator.py
    participant R as inputs.InputReader
    participant T as const.py tables
    participant E as external_heat / room_source
    participant F as freq_control / quiet_windows / running_signal
    participant W as InputReturnWatch
    participant L as ledger.MonthlyLedger

    C->>R: entry_reader(hass, config, now=dt_util.utcnow)
    C->>R: read(solar, grid_fee when mode==entity, ...)
    R->>T: age_limit_for + INPUT_PLAUSIBLE_RANGE_C
    C->>E: _update_external_heat_detection(reader)
    E->>R: read(room_source_*, valve_outlet, wood_*, disinfection)
    C->>W: _input_health = reader.health; arm(reader.health)
    C->>F: resolve_reading / compose_with_silent / source(..., reader)
    F->>R: read / read_state_power_kw
    C->>L: fee=NaN when pending["grid_fee"] is None (refused, never 0.0)
```

## 2. Minimal Clean Design (by issue)

### A. Freshness tables & barriers (`const.py`, `tools/audit/classes/n_staleness.py`)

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

Update `tests/features.py:24860-24880` (`_r10st_same`): remove the 4 room-source keys and (if approved) the 3 electric-heat keys. Note none of the 5 new keys belong in `_r10st_same`.

### B. Irradiance & fallback trajectory (`#4491`, `#4492`, `#4446`)

1. **`#4491` (from `prework/r12/4491`):** `coordinator.py:3859` annotates `self._solar_radiation: float | None = 0.0`. In `_update_current_state` (`:6612-6623`), whenever `solar.problem != "not_configured" or self._open_meteo is not None`, compute `irradiance = solar.ok_value` (fallback to `self._open_meteo.current_irradiance(dt_util.utcnow())` when `None`), assign `self._solar_radiation = irradiance`, and set `state.solar_radiation = 0.0 if irradiance is None else irradiance` (so `is_sunlit_interval` reads `False` and `_weather_series` receives a `float`). With no source configured, both stay `0.0`. In `_build_data_dict` (`:7717-7720`), `"solar_heat_gain"` is `None if self._solar_radiation is None else self._thermal_model.compute_solar_gain(self._solar_radiation)`. `payload.py:851-852` widens both to `float | None`.
2. **`#4492` (from `prework/r12/4492`):** `_fabricated_forecast(state)` (`coordinator.py:3160-3185`) drops the `5.0` fallback and returns `[r for r in rows if r["temperature"] is not None]` (absurd/missing/unparseable temperature yields `[]`, while absurd wind still drops to `None`). In `_fetch_weather_forecast` (`:6925`), set `self._solar_radiation_forecast = [0.0] * len(self._weather_forecast)` so length invariant holds when empty. Update docstring at `:3161-3173` and `:6868-6870`.
3. **`#4446` merged into `#4492`:** In `_weather_series`'s no-forecast branch (`coordinator.py:7125-7134`), replace `[self._solar_radiation] * n_steps` with:
   ```python
   cur_solar = getattr(self, "_ctx", self)._current_state.solar_radiation
   solar_steps = [] if n_steps <= 0 else [cur_solar] + [0.0] * (n_steps - 1)
   ```
   Step 0 carries the live measured reading (or `0.0` if lost per `#4491`); steps `1..n_steps-1` (including night steps) carry `0.0`. Align `docs/configuration.md:87` with `strings.json:249,283,1599` (remove "stands in for the whole horizon"; state that the sensor supplies only the current step when no forecast is available, and later steps are `0` until a forecast arrives). `strings.json:249,283,1599` and `translations/{da,de,en,fi,nb,sv}.json` already state that expected sun later comes from the solar irradiance source; leave unchanged unless wording clarification is wanted.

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
   Notice: no `.ok_value` token in `coordinator.py`, so `tests/features_inputs.py:2173` (`_OV_LINES`) stays unaffected; `EntryConfig.from_mapping` keeps `tests/features.py:64294` (passing a plain `dict`) working; `inputs.py` stays untouched (zero overlap with `R12-SEAM-inputs-guards`).
2. **`#4495`:** `_pv_export_price` (`coordinator.py:9542-9549`) calls `_entity_price(self.hass, ctx._config, CONF_PV_EXPORT_PRICE_ENTITY)` when configured, falling back to `self.effective_config.pv_export_price` on `None` (missing, unavailable, stale, or non-numeric).
3. **`#4487` (aligned to `ADR-R12-002` — missing, never held or fabricated `0.0`):**
   - In `_update_current_state` (before `:6705`), when `self._grid_fee_schedule().mode == MODE_ENTITY` (`grid_fee.MODE_ENTITY`, `grid_fee.py:97`), call `reader.read(CONF_GRID_FEE_ENTITY)` so the slot appears in `_input_health` and `_input_returns.arm(reader.health)`.
   - `_current_grid_fee(self, when: datetime) -> float | None` (`coordinator.py:7486-7490`): in `grid_fee.MODE_ENTITY`, if `_grid_fee_entity_value(...)` is `None`, return `None` (do **not** call `schedule.current_fee` which coerces `None -> 0.0`). In `MODE_NONE` / `MODE_RULES`, unchanged (`float`).
   - `_get_current_price` (`:7382`): `return None if spot is None or (fee := self._current_grid_fee(dt_util.now())) is None else spot + fee`.
   - `_grid_view` (`:7910`): `"current_grid_fee": None if fee is None else round(fee, 4)`; `payload.py:962` widens `current_grid_fee: float | None`.
   - `pending["grid_fee"]` (`:9870`): stores `float | None`.
   - `_accumulate_energy` (`:10107, 10129-10130`): `fee = finite_float(pending.get("grid_fee"), float("nan"))`; guard `if np.isfinite(fee) and fee != 0.0:` before `self._ledger.add(when, "grid_fee", kwh=energy, sek=energy * fee)` (matching `#2229`'s spot-price contract; `ledger.py:386` also refuses non-finite `sek`). Notice `self._energy_totals` still records `kwh`, and `price` is `None` (no cost booked) when `_get_current_price()` returned `None`.
   - `_fee_series` (`:7406-7412`) stays finite via `GridFeeSchedule.fee_vector` / `current_fee` so `prices + self._fee_series(...)` (`:7085`) never injects `NaN` into the optimizer; `tests/features.py:18243,18247` stays green.
   - **Contract note vs finder `--perturb`:** `fee_unavailable.py --perturb` held the last finite fee (`0.8000` / `0.4000`). `ADR-R12-002` rejects holding an unmeasured value: unavailable/unknown/stale reports missing (`current_grid_fee is None`, no `grid_fee` line booked, `price is None`, `InputHealth` records the slot).

### D. Frequency & meter reads (`#4488`, `#4490`)

1. **`freq_control.resolve_reading` (`freq_control.py:85-125`):** Add keyword-only `*, reader: InputReader | None = None`. Build `r = reader if reader is not None else InputReader(SimpleNamespace(states=SimpleNamespace(get=get_state)), {CONF_COMPRESSOR_FREQ_ENTITY: number_id, CONF_COMPRESSOR_FREQ_SENSOR: sensor_id})`.
   - Number entity (if `number_id`): fetch range from `get_state(number_id)` (preserving existing `min`/`max` attribute behavior even if value is stale), and check `nr = r.read(CONF_COMPRESSOR_FREQ_ENTITY, entity_id=number_id)` when `not sensor_id`; return `(nr.value if nr.ok else None, hz_min, hz_max, source)` (or `(None, 0.0, 0.0, source)` if state is `None`, matching `tests/features.py:27767`).
   - Sensor entity (if `sensor_id`): `sr = r.read(CONF_COMPRESSOR_FREQ_SENSOR, entity_id=sensor_id)`; return `(sr.value if sr.ok else None, hz_min, hz_max, source)`.
   - `coordinator.py:10475-10485` (`_freq_entity_reading`) passes `reader=entry_reader(self.hass, cfg, now=dt_util.utcnow)`. Dead polling and future-stamped readings yield `None` (no fold in `_freq_map`, `reported_hz=None`, no strike in `_freq_watchdog.note_report`).
   - Update `freq_control.py:346-349` comment only if needed (it already defers missing readings to staleness).
2. **`quiet_windows.py` (`:365-445, 513-525`):** Add optional keyword-only `*, reader: InputReader | None = None` to `_power_entity_kw`, `measured_ceiling_kw`, `silent_cap_kw`, and `compose_with_silent`. Inside `measured_ceiling_kw`, construct `r = reader if reader is not None else entry_reader(SimpleNamespace(states=SimpleNamespace(get=get_state)), EntryConfig.from_mapping(config))`, read power with `r.read_state_power_kw(CONF_POWER_ENTITY, entity_id=power_id, sign="positive")`, and pass `reader=r` to `freq_control.resolve_reading`. `coordinator.py:6237-6240` hoists `reader` to share with `hybrid_source.forecast`; `coordinator.py:11017-11024` shares `reader` in the scratch solve.
   - Untimestamped stubs (`tests/config_flow_steps.py:9724`, `tests/manual_plan.py`) pass `InputReader`'s age gate unchanged (`inputs.py:1202-1204`).
   - `quiet_windows.py` stays HA-free; standalone callers passing timestamped states frozen at a past `dt_util.freeze` instant must pass `reader=InputReader(..., now=dt_util.utcnow)` (otherwise `InputReader._utcnow()` uses real UTC).
3. **`running_signal.py:79-98`:** `source()` already has `hass` and `cfg` and already imports `dt_util` (`:41`). Inside `reader()`, build `r = entry_reader(hass, cfg, now=dt_util.utcnow)`, pass `reader=r` to `resolve_reading` (when `sensor`) and call `r.read_state_power_kw(CONF_POWER_ENTITY, entity_id=meter, sign="clamp")` (when `meter`).

### E. DHW inlet probe & external-heat reader (`#4563`, `#4494`)

1. **`#4563`:** Delete `DHW_INLET_MAX_AGE_MINUTES` (`coordinator.py:1660`). Change `_dhw_inlet_c(hass: HomeAssistant, entity_id: Any, *, reader: InputReader | None = None) -> float | None` (`coordinator.py:2986-2999`) to:
   ```python
   r = reader if reader is not None else entry_reader(hass, EntryConfig.from_mapping({}), now=dt_util.utcnow)
   reading = r.read(CONF_DHW_INLET_ENTITY, entity_id=entity_id)
   return reading.value if reading.ok else None
   ```
   `_live_sensor_fields` (`:3002-3011`) reuses one `reader` for both `CONF_DHW_INLET_ENTITY` and `CONF_BUFFER_ROOM_TEMP_ENTITY`. Zero `age_of(`/`state_age(`/`max_age_minutes =` calls remain outside `inputs.py` (enumerating grep drops `1 -> 0`). Update `tests/guard_pins.py:6006,6013` to read `const.INPUT_MAX_AGE_MINUTES[const.CONF_DHW_INLET_ENTITY]` and supply `last_reported` on the polling-limit pin (on-change now stays valid past 24 h). `tests/finite_boundary.py:3038-3044` (`-5.0` inclusive) stays green via `DHW_INLET_RANGE_C`.
2. **`#4494`:** Change `_update_external_heat_detection(self, reader: InputReader | None = None) -> None` (`coordinator.py:5245-5279`) to reuse `reader` when supplied (falling back to `entry_reader(...)` for standalone test calls like `tests/features_plan.py:1050`, `tests/features_inputs.py:760,2838`, `tests/guard_pins.py:3669`). In `_update_current_state` (`:6703-6715`), call `self._update_external_heat_detection(reader)` **before** `self._input_health = reader.health` and `self._input_returns.arm(reader.health)`. (Verified: `_update_external_heat_detection` reads `_config`, `_thermal_params`, `_current_state`, `_measured_power`, `_pump_signals`, `_commanded_power()` — none depend on `_input_health`, `_learner_freezes`, or `_current_humidity()`.) All 8 slots (`CONF_ROOM_SOURCE_{A,B}_{SURFACE,POWER,FLAG}_ENTITY`, `CONF_VALVE_OUTLET_TEMP_ENTITY`, `CONF_WOOD_TANK_{TOP,BOTTOM}_ENTITY`) land in `InputHealth` and `InputReturnWatch`.

## 3. Decisions Routed (not guessed)

- **`decision: owner` — `D1-k2-C3` (`#4493`) vs `D14-s2-01` (Round 11) on electric-heat flags:**
  - Option A (recommended, matches `#4493` + `ADR-R12-002`): set `CONF_HEAT_PUMP_{BACKUP_HEATER,DHW_BOOSTER,CAPACITY_LIMITED}_ENTITY` to `math.inf` in `INPUT_ON_CHANGE_MAX_AGE_MINUTES`, remove them from `_r10st_same` (`tests/features.py:24874`), narrow `inputs.py:333` `PUSHED_FLAG_KEYS` to the 3 remaining fast/safety flags (`fault`, `defrost`, `online`), update `tests/features_plan.py:976` (`len == 3`, plus assert the 3 electric-heat flags stay `ok` on-change and `stale` polling), and give `tests/features.py:35153` `last_reported=minutes_ago(80, _PS_NOW)` (polling).
  - Option B (keep `D14-s2-01`): leave those 3 keys at `30.0` in `INPUT_ON_CHANGE_MAX_AGE_MINUTES` and record `D1-k2-C3` as accepted trade-off (`n_staleness.py` holds 3 additional flags: `21` instead of `18`).
- **`decision: orchestrator` — Scope additions to roster `files` list:**
  - Fix roster typo `strings.js` -> `custom_components/heatpump_optimizer/strings.json` (only if edited; currently only `docs/configuration.md:87` needs editing).
  - Add `tools/audit/classes/n_staleness.py`, `dev/audit/config/class_ratchet.json`, `tests/guard_pins.py`, and (if Option A above) `inputs.py` + `tests/features_plan.py`. Coordinate `inputs.py` and `tests/features_inputs.py` with unmerged `R12-SEAM-inputs-guards` (`origin/fix/r12-seam-inputs-guards`, `221809091e`).
  - Confirm `#4764`/`#3774` close at `n_staleness.py` `flagged=18` (or `21` under Option B), not `0`, with the remaining intentional/un-audited seams held in `class_ratchet.json` per `ADR-R12-029`.

## 4. Alternatives Rejected

1. **Per-source age checks in `freq_control.py`, `quiet_windows.py`, `running_signal.py`, and `_dhw_inlet_c`:** rejected — creates multiple owners for freshness and bypasses `InputHealth`, `staleness_max_age_scale`, `staleness_watchdog_enabled`, `source_polls`, and `n_staleness.py` (`ADR-R12-002`).
2. **Hold last finite grid-fee entity reading per entity (`fee_unavailable.py --perturb`):** rejected — requires a new coordinator cache attribute and runs billing/publication on a value nobody measured (`ADR-R12-002`).
3. **Keep `5.0 °C` fallback in `_fabricated_forecast` behind a repair issue:** rejected — plans a 48 h horizon on an invented temperature while `_weather_series` already has the measured outdoor-temperature path (`ADR-R12-002`).
4. **Add `InputReader.read_price_per_kwh` in `inputs.py` now:** rejected to avoid colliding with unmerged `R12-SEAM-inputs-guards` (`inputs.py` owner); `_entity_price` still calls `InputReader.read` directly. Revisit as a move onto `InputReader` after `inputs-guards` merges if desired.
5. **Keep `DHW_INLET_MAX_AGE_MINUTES = INPUT_MAX_AGE_MINUTES[...]` alias in `coordinator.py`:** rejected — `n_staleness.py:67-69` flags any non-literal `*_MAX_AGE_MINUTES` module constant as `unknown`.

## 5. Sibling-Site Enumeration (verified at `89df4c1b29`)

Commands run against `custom_components/heatpump_optimizer/*.py`:
- `age_of(|state_age(|state_stamp(|max_age_minutes *= *[^U]` (excluding `inputs.py`): 1 site — `coordinator.py:2995` (`_dhw_inlet_c`, **in scope `#4563`**).
- `state_power_kw(`: 4 sites — `inputs.py:1378` (owner), `coordinator.py:9556` (already uses `read_state_power_kw`), `quiet_windows.py:375` + `running_signal.py:93` (**in scope `#4490`**), `coordinator.py:8559` (state-change event `new_state`, out of scope).
- `_freq_entity_reading|resolve_reading`: `coordinator.py:10479` (callers `:10525`, `:10584`, `:10620`), `quiet_windows.py:413`, `running_signal.py:92` (**all 3 in scope `#4488`, `#4490`**).
- `_entity_price|_grid_fee_entity_value|_pv_export_price`: `coordinator.py:2924, 2929, 6173, 7408, 7489, 9539, 9542` (**all in scope `#4487`, `#4495`**). `scenario_savings.py:142-231` is unrelated (`_entity_price_check`).
- `_solar_radiation\b`: `coordinator.py:3859, 6615, 6622, 7132, 7717, 7719` (**all in scope `#4491`, `#4446`**). `sensor.py:875` coerces `solar_heat_gain=None` to `0.0` in attribute (carried note below); `climate.py:255-260`, `diagnosis.py:62`, `coordinator.py:9135,9192,9877,10393` read `state.solar_radiation` or tolerate `None`.
- `_fabricated_forecast`: `coordinator.py:3160, 6924` (**in scope `#4492`**).
- `entry_reader(` in `coordinator.py`: `:5252` (**in scope `#4494`**), `:6237` (hoisted for `:6240`), `:6549` (cycle reader), `:11024` (hoisted for `:11017`), `:3009` (shared with `#4563`); `:8054, 8931, 9556, 9570, 9885` are on-demand reads outside `_update_current_state`'s watch arm (out of scope).
- `if .*\.ok` inside `_update_current_state` (`:6539-6745`), unverified candidates from `prework/r12/4491`:
  - `outdoor` (`:6562-6571`): falls back to `forecast_outdoor_now`, else retains `prior`; `reading_ok` and `frost_hold` read `health`. Unverified — carry.
  - `valve_target` (`:6594-6596`): intentionally un-aged (`const.py:1863-1869`, human setpoint). Unverified — carry.
  - `dhw` (`:6627-6634`, `:7743`): `reading_ok` marks status, `_dhw_probe_temperature` gates on `_learning_frozen`. Unverified — carry.

## 6. Exact Edits Planned

| File | Changes |
|---|---|
| `custom_components/heatpump_optimizer/const.py` | Add `DHW_INLET_RANGE_C`, 5 keys in `INPUT_MAX_AGE_MINUTES` / `INPUT_ON_CHANGE_MAX_AGE_MINUTES`, `CONF_DHW_INLET_ENTITY` in `INPUT_PLAUSIBLE_RANGE_C`; update 4 room-source keys (and 3 electric-heat keys if Option A) in `INPUT_ON_CHANGE_MAX_AGE_MINUTES`. |
| `custom_components/heatpump_optimizer/coordinator.py` | Apply `prework/r12/4491` (`_solar_radiation: float | None`, clear-on-loss, `solar_heat_gain`); apply `prework/r12/4492` (`_fabricated_forecast` returns `[]`, `[0.0] * len(...)`); `#4446` step-0-only solar in `_weather_series`; delete `DHW_INLET_MAX_AGE_MINUTES`; route `_dhw_inlet_c` / `_live_sensor_fields` through `InputReader`; route `_entity_price`, `_grid_fee_entity_value`, `_pv_export_price` through `InputReader`; read `CONF_GRID_FEE_ENTITY` in `_update_current_state` when `mode == "entity"`; `_current_grid_fee` -> `float | None`, `_get_current_price` / `_grid_view` / `_accumulate_energy` refuse `None`/`NaN`; `_freq_entity_reading` passes `reader`; hoist `reader` for `compose_with_silent` (`:6240`, `:11017`); `_update_external_heat_detection(reader=None)` called before `_input_health` and `_input_returns.arm`. |
| `custom_components/heatpump_optimizer/payload.py` | `ThermalView.solar_radiation: float | None`, `ThermalView.solar_heat_gain: float | None`, `GridView.current_grid_fee: float | None`. |
| `custom_components/heatpump_optimizer/freq_control.py` | `resolve_reading(..., *, reader: InputReader | None = None)` gates value through `InputReader.read` while preserving range attributes from number entity. |
| `custom_components/heatpump_optimizer/quiet_windows.py` | Optional `*, reader: InputReader | None = None` on `_power_entity_kw`, `measured_ceiling_kw`, `silent_cap_kw`, `compose_with_silent`; route power via `read_state_power_kw` and freq via `resolve_reading(..., reader=r)`. |
| `custom_components/heatpump_optimizer/running_signal.py` | `source()`'s `reader()` constructs `entry_reader(hass, cfg, now=dt_util.utcnow)` and routes freq and power through it. |
| `docs/configuration.md` | Line `:87`: state that the solar sensor fills only step 0 when no forecast is available; later steps carry `0` until a forecast arrives. |
| `custom_components/heatpump_optimizer/inputs.py` (only if Option A) | Narrow `PUSHED_FLAG_KEYS` (`:333`) to `fault`, `defrost`, `online`. |
| `tests/features_inputs.py` | Add `CONF_SOLAR_RADIATION_ENTITY` to `_OV_KEYS` and `solar` to `_OV_LINES` regex; add checks for `#4491`, `#4488`, `#4490`, `#4495`, `#4487`, `#4563`, `#4493` (room-source), `#4494`. |
| `tests/features_cycle.py` | Add `#4492` + `#4446` checks (empty forecast fabricates nothing, step 0 only carries live solar reading, night steps are `0.0`). |
| `tests/features.py` | Update `_r10st_same` (`:24860-24880`); update `tests/features.py:35153` to polling state if Option A. |
| `tests/features_plan.py` | If Option A, update `D14-s2-01` check (`:961-983`). |
| `tests/guard_pins.py` | Lines `:6006, 6013`: read `const.INPUT_MAX_AGE_MINUTES[const.CONF_DHW_INLET_ENTITY]` and supply `last_reported` on the polling-expiry pin. |
| `tools/audit/classes/n_staleness.py` & `dev/audit/config/class_ratchet.json` | Add `QUIET` entries for the 4 room-source keys and 5 new keys (`CONF_ROOM_SOURCE_{A,B}_SURFACE_ENTITY: 360.0`, rest `INF`); lower `N-staleness` `count` from `25` to `18` (or `21` under Option B). |

## 7. Evidence, Mutation Proofs & Null Controls

| Issue | Finder harness (`INTAKE.json` / `REVERIFY.tsv`) | Failing test / file | Null control | Mutation proof target |
|---|---|---|---|---|
| `#4491` | `r12pre/find/D1-k2`: `E/solar_holdover.py` | `tests/features_inputs.py` | live sensor `650 -> 650`; Open-Meteo `80 -> 80`; no source `0.0/0.0` | `coordinator.py` solar clear (`GUARD_OFF`/`STMT_DEL`), `:7132` (`LINE_REVERT`), `payload.py:851-852` (`STMT_DEL`) |
| `#4492` | `r12pre/find/D1-k2`: `E/weather_fabricated_default.py` | `tests/features_cycle.py` | available weather `-8.0 °C` still fabricates 48 rows, stale from birth | `coordinator.py:3185` (`LINE_REVERT`), `:6925` (`CONST_SWAP`) |
| `#4446` | `r12pre/find/D17-k2`: `k2/a_solar_sensor_horizon.py` | `tests/features_cycle.py` | forecast present `0` night steps; sensor unset `0` night steps | `coordinator.py:7132` (`[cur_solar] * n_steps` revert) |
| `#4487` | `r12pre/find/D1-k2`: `C/fee_unavailable.py` | `tests/features_inputs.py` | live `0.40 SEK/kWh` books `0.8000 SEK`, publishes `0.4000`; `mode=rules` unchanged | `_current_grid_fee` `None` branch, `_accumulate_energy` `np.isfinite(fee)` guard |
| `#4495` | `r12pre/find/D1-k2`: `E/export_price_age.py` | `tests/features_inputs.py` | fresh (1 min) uses live `0.83`; `unavailable` uses static `0.10` | `_entity_price` `not reading.ok` guard |
| `#4488` | `r12pre/find/D1-k2`: `C/freq_stale.py` | `tests/features_inputs.py` | live polled (1 min) folds `1`, reports `1`, latch `0` | `freq_control.resolve_reading` `sr.ok` / `nr.ok` guards |
| `#4490` | `r12pre/find/D1-k2`: `D/meter_age_bypass.py` | `tests/features_inputs.py` | fresh meter (2 min) delivers cap & class | `quiet_windows.measured_ceiling_kw` & `running_signal.source` `read_state_power_kw` calls |
| `#4563` | `r12pre/find/D14-k2`: `nstale_dhw_inlet.py` | `tests/features_inputs.py`, `tests/guard_pins.py` | polling probe silent 25/36/72 h refused `3/3`; 2 h old kept | `_dhw_inlet_c` `reading.ok` guard + `const.py` on-change `math.inf` |
| `#4493` | `r12pre/find/D1-k2`: `E/room_source_power_onchange.py` (+ `C/flag_held_on.py`) | `tests/features_inputs.py`, `tests/features.py` | polling re-report each cycle: `0` unknown/frozen; polling flags still expire at 30 min | `const.py` `INPUT_ON_CHANGE_MAX_AGE_MINUTES` entries |
| `#4494` | `r12pre/find/D1-k2`: `E/return_watch_scope.py` | `tests/features_inputs.py` | `CONF_SOLAR_RADIATION_ENTITY` watched/flagged `1` before and after | `_update_current_state` call order before `arm(reader.health)` |

- **Goldens:** none expected to drift (`coord_grid_fee.json` uses `grid_fee_mode: "rules"`, all other `coord_*.json` use `none`/unconfigured solar/freq). Confirm with `GOLDEN_MODE=drift`.

## 8. Regression / Edge Risks & Notes for the Fixer

1. **Future-stamped `on_change` sensors on `math.inf` keys:** `inputs.py:max_age_for` (`:300-313`) returns `None` for `math.inf`, so `inputs.py:1211` (`limit is not None and future`) skips the future-stamp gate when `last_reported == last_updated > now`. `freq_stale.py`'s `future` arm has `last_reported > last_updated` (polling -> `30.0`, caught). Carry checking `future` independently of `limit` to `R12-SEAM-inputs-guards`.
2. **`quiet_windows` standalone clock:** `meter_age_bypass.py` freezes `dt_util.freeze(NOW)` at `2026-12-10` and calls `silent_cap_kw(cfg, hass.states.get, P_MAX)` without a `reader`. Because `quiet_windows.py` stays HA-free, standalone calls without `reader` use stdlib UTC. Fixer documents this in verification (drive via coordinator or inject `reader=InputReader(..., now=dt_util.utcnow)`).
3. **`sensor.py:875` attribute coercion:** `SolarIrradianceSensor.extra_state_attributes` writes `round(data.get("solar_heat_gain", 0.0) or 0.0, 3)`, publishing `0.0` in the attribute while `SolarHeatGainSensor` publishes `None`/`unknown`. `Carry: R12-SEAM-entity-metadata` or next sensor-surface PR (do not expand this PR).
4. **Hot-file order (`origin/plan/r12` `PLAN.md`):** `const.py` (`dead-state -> structure-counters -> inputs-freshness -> modes`), `tests/features_inputs.py` (`inputs-guards -> store -> inputs-freshness -> learners-dhw -> modes`), `strings.json` (not edited here). Re-read `R12-SEAM-inputs-guards` diff if it merges first.
5. **Prework cleanup (`ADR-R12-020`):** delete `PREWORK.md` from `prework/r12/4491` before opening the PR (`tests/entities.py` rejects unclassified files). Record improved `structure.py` rows in the commit message via `python3 tests/structure.py --record`.

## 9. Architecture Score & Structural Budgets

- **Zero `tests/structure_budgets.json` raises.** No payment analysis required.
- `prework/r12/4491` alone improved `class_excess_loc` (`16409->16407`), `max_class_loc` (`7439->7437`), `module_excess_loc` (`21492->21490`), `seam_cut_total` (`416->414`), and `archscore` `dS +0.0034` (`coord_footprint 2518->2512`).
- Remaining edits keep `coordinator_attrs` (`132`), `coordinator_multiassigned_attrs` (`99`), `const_modules_over_50` (`4`: `quiet_windows` `14`, `freq_control` `3->5`, `coordinator` `98`), `import_cycle_modules` (`0`), `duplication_copies` (`3`), and `untyped_payload_keys` non-worsening. Deleting `DHW_INLET_MAX_AGE_MINUTES` and routing `_dhw_inlet_c` / `_entity_price` through `InputReader` trims `coordinator.py` LOC further. Fixer must run `tools/audit/archscore/score.py --diff <BASE>` and `python3 tests/structure.py` before handoff.

## 10. Class Roll-up Closure Criteria (`ADR-R12-029`)

- **`#4764` (`R12-N-staleness`, members `#4493`, `#4563`) and `#3774` (`N-staleness`):**
  - Enumerator: `tools/audit/classes/n_staleness.py` (`--controls` verified: `null=0`, `perturb=1`).
  - At `89df4c1b29`, `RESULT seams=43 flagged=25` (`class_ratchet.json` `count: 25`, `measured_at: 99eb4ec1c3`).
  - Post-fix: `seams=47` (`-1` `DHW_INLET_MAX_AGE_MINUTES`, `+5` new keys), `flagged=18` under Option A (`-4` room-source keys, `-3` electric-heat flags) or `21` under Option B.
  - Remaining 18 entries held in `class_ratchet.json` with cited reasons: 6 intentional fails-safe (`SOLAR_RADIATION`, `PV_PRODUCTION`, `VALVE_OUTLET_TEMP`, `WOOD_TANK_TOP`, `WOOD_TANK_BOTTOM`, `EXTERNAL_HEAT` number-only), 3 `PUSHED_FLAG_KEYS` (`FAULT`, `DEFROST`, `ONLINE`), 1 `MODE_LAST_GOOD_MAX_AGE_MINUTES`, and 8 pre-existing `quiet=unknown` keys outside this group (`BUFFER_ROOM_TEMP`, `pv_forecast_entities`, `HEAT_PUMP_DUTY`, `HOUSE_FLOW_METER`, `HOUSE_SUPPLY_TEMP`, `HOUSE_RETURN_TEMP`, `COP`, `HYBRID_SOURCE_COST`).
  - `#4563` grep check (`age_of(|state_age(|state_stamp(|max_age_minutes *= *[^U]` outside `inputs.py`): `0` sites.
- **`#4754` (`R12-N12-fabricated-fallback`, members `#4492`, `#4487`, `#4446`):**
  - No enumerator yet in `tools/audit/classes/`. Closes on member fixes plus sweep cited in PR body:
    - `grep -n '_solar_radiation\]' custom_components/heatpump_optimizer/coordinator.py` -> `0` sites.
    - `grep -n '_fabricated_forecast' custom_components/heatpump_optimizer/coordinator.py` -> `[]` on missing/absurd temperature; no `5.0` literal fallback.
    - `grep -n 'pending.get("grid_fee")' custom_components/heatpump_optimizer/coordinator.py` -> `float("nan")` default, never `0.0`.
    - `grep -n 'current_fee(' custom_components/heatpump_optimizer/coordinator.py` -> `_current_grid_fee` returns `None` when `mode == "entity"` and reading is `None`.
