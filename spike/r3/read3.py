"""Round 3 spike: copy-free read proof, derived field comparisons, list-valued entity checks,
unread-key/entity refusal, and coordinator-internal drop controls (Revise Point 1).

Fixes every bullet of round-2 verdict a8e3ac01b817 Revise Point 1:
1. Excludes whole-mapping copies (dict(config) / {**config} / items() / values() / __iter__)
   from read tracking so dict(EntryConfig.from_mapping({"totally_unused_fake_key": 123, ...}))
   does NOT mark "totally_unused_fake_key" as read.
2. Includes list-valued entity keys (CONF_PV_FORECAST_ENTITIES, CONF_ROOM_TEMPERATURE_ENTITIES,
   CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES, and any CONF_* key ending in _entity/_entities/_sensor)
   instead of matching "matrix" in str(val) (which missed lists and falsely caught tibber_token).
3. Refuses the row (refused=True) whenever unread_ents or unread_stored is non-empty (and also
   separates disqualified_levels so tests can either refuse the row or disqualify the level).
4. Derives expected values from stored + live HA state for tariff/PV/cap/duty/away fields
   (peak_price_per_kw, peak_threshold_kw, pv_export_price, power_caps_extra, baseline_load_kw,
   duty_switch_unlatched, mode_leg_dhw_min_minutes, mode_leg_heat_min_minutes, serves_duty_legs,
   and away-folded comfort_temp_day, comfort_temp_night, target_temp, min_temp, max_temp,
   dhw_min_temp, dhw_daily_consumption) rather than skipping them.
5. Adds planted controls where coord.effective_config.raw == stored (ec_diff == []) yet the
   coordinator drops (a) a special day and (b) a non-ThermalParameters key before
   optimize_in_process, plus (c) an unread declared key/entity, proving the proof catches all.
"""
import asyncio
import json
import sys
from collections.abc import Mapping
from dataclasses import fields
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT / "custom_components")]
sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402
import gen3  # noqa: E402
import generality_matrix as M  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    away as away_mod,
    const as C,
    coordinator as cm,
    duty_switch,
    entry_config as ec_mod,
    quiet_windows,
    solve_record,
)
from heatpump_optimizer.duty_switch import DutySwitchLearner  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from heatpump_optimizer.tariff import CapacityTariff, peak_tariff_hours, peak_tariff_months  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402
from profiles import prices, weather  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
KNOWN = {v for k, v in vars(C).items() if k.startswith("CONF_") and isinstance(v, str)} | {"name"}
ENTITY_KEYS = {
    v for k, v in vars(C).items()
    if k.startswith("CONF_") and isinstance(v, str) and v.endswith(("_entity", "_entities", "_sensor"))
}
RUNTIME_TP = {
    "dhw_inlet_current",
    "defrost_derate",
    "ambient_humidity",
    "dhw_hourly_draw_pattern",
    "buffer_room_current",
}
EC_FIELDS = {f.name for f in fields(ec_mod.EntryConfig) if f.name != "raw"}
# Only truly per-solve framing / learner-derived values (none of the tariff/PV/cap/away/duty keys).
SKIP_OC_RUNTIME = {
    "horizon_hours",
    "time_step_minutes",
    "cycling_cost",
    "comfort_weight",
    "holiday_dates",
    "peak_today",
    "duty_switch_stop_probability",
    "duty_switch_off_seconds",
    "duty_leg_before",
    "duty_leg_stopped",
    "dhw_approach_minutes",
    "away_until",
    "away_band",
    "unwidened_min_temp",
    "price_risk_lambda",
}


class CopyFilter:
    """Suppresses whole-mapping copies (dict(m), {**m}, items(), values(), __iter__) from read tracking.

    In CPython 3.12, dict(mapping) and {**mapping} call mapping.keys(), exhaust __iter__(),
    then call mapping.__getitem__(k) for every key in exact insertion order in the same caller
    frame. Buffering that exact sequence and dropping it when complete keeps real single-key
    mapping[k] reads tracked while refusing to mark untouched keys read by a copy.
    """

    def __init__(self, log: set[str]):
        self.log = log
        self.in_view = 0
        self.suppress_raw = 0
        self.pending: dict[int, list[Any]] = {}

    def on_keys(self, obj: Any, keys: list[str], caller_code: Any) -> None:
        if keys:
            self.pending[id(obj)] = [keys, [], 0, caller_code]

    def on_getitem(self, obj: Any, key: Any, caller_code: Any) -> bool:
        """Returns True if this lookup belongs to a copy/view and must NOT log."""
        if self.in_view > 0:
            return True
        st = self.pending.get(id(obj))
        if st is not None:
            keys, buf, idx, code = st
            if caller_code is code and idx < len(keys) and key == keys[idx]:
                buf.append(key)
                st[2] += 1
                if st[2] == len(keys):
                    del self.pending[id(obj)]
                return True
            self.log.update(k for k in buf if isinstance(k, str))
            del self.pending[id(obj)]
        if isinstance(key, str):
            self.log.add(key)
        return False

    def flush(self) -> None:
        for _obj_id, (_keys, buf, _idx, _code) in list(self.pending.items()):
            self.log.update(k for k in buf if isinstance(k, str))
        self.pending.clear()


class TrackedRaw(Mapping):
    """Wraps EntryConfig.raw to record genuine single-key reads, excluding whole-mapping copies."""

    def __init__(self, data: Mapping[str, Any], cf: CopyFilter):
        self._data = dict(data)
        self._cf = cf

    def __getitem__(self, key: str) -> Any:
        if self._cf.suppress_raw == 0:
            self._cf.on_getitem(self, key, sys._getframe(1).f_code)
        return self._data[key]

    def get(self, key: str, default: Any = None) -> Any:
        if self._cf.suppress_raw == 0 and self._cf.in_view == 0 and isinstance(key, str):
            self._cf.log.add(key)
        return self._data.get(key, default)

    def __contains__(self, key: object) -> bool:
        if self._cf.suppress_raw == 0 and self._cf.in_view == 0 and isinstance(key, str):
            self._cf.log.add(key)
        return key in self._data

    def keys(self):
        self._cf.on_keys(self, list(self._data.keys()), sys._getframe(1).f_code)
        return super().keys()

    def __iter__(self):
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)


def _value(key: str, *, away_on: bool = False) -> str:
    k = key.lower()
    if "grid_fee_entity" in k:
        return "1.50"
    if "away_presence" in k:
        return "not_home" if away_on else "home"
    if "heat_pump_mode" in k:
        return "Heating+DHW"
    for word, val in (
        ("indoor_humidity", "40"),
        ("humidity", "85"),
        ("lower_floor", "21"),
        ("indoor", "21"),
        ("outdoor", "-3"),
        ("supply", "38"),
        ("return", "32"),
        ("buffer", "42"),
        ("dhw_temp", "50"),
        ("wood_tank_top", "60"),
        ("wood_tank_bottom", "40"),
        ("temp", "35"),
        ("power", "0.0"),
        ("energy", "1000"),
        ("flow", "12"),
        ("freq", "0"),
        ("price", "1.0"),
        ("fault", "off"),
        ("switch", "on"),
        ("capacity_limited", "off"),
        ("calendar", "off"),
    ):
        if word in k:
            return val
    return "off"


def _unit(key: str) -> str | None:
    k = key.lower()
    return {
        "temp": "°C",
        "power": "kW",
        "energy": "kWh",
        "flow": "L/min",
        "freq": "Hz",
        "humidity": "%",
    }.get(next((w for w in ("temp", "power", "energy", "flow", "freq", "humidity") if w in k), ""), None)


def _extract_entities(cfg: Mapping[str, Any]) -> dict[str, list[str]]:
    """Extract all mapped entity IDs, including list/tuple-valued entity keys."""
    out: dict[str, list[str]] = {}
    for key, val in cfg.items():
        if key not in ENTITY_KEYS:
            continue
        if isinstance(val, str) and val:
            out[key] = [val]
        elif isinstance(val, (list, tuple)):
            ids = [str(e) for e in val if isinstance(e, str) and e]
            if ids:
                out[key] = ids
    return out


def make_hass_and_coord(cfg: dict, climate: str = "winter_cold", price: str = "winter_typical"):
    dt_util.freeze(NOW)
    hass = FakeHass()
    ot, _, _, _ = (np.asarray(x, float) for x in weather(climate, datetime(2026, 1, 15)))
    px = np.asarray(prices(price, datetime(2026, 1, 15)), float)
    away_on = bool(cfg.get(C.CONF_AWAY_ENABLED, False))
    for key, ids in _extract_entities(cfg).items():
        for e in ids:
            hass.states.set(
                e,
                FakeState(
                    _value(key, away_on=away_on) if "outdoor" not in key else f"{ot[24]:.1f}",
                    unit=_unit(key),
                ),
            )
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    h = NOW - timedelta(hours=6)
    coord._prices = [
        {"total": float(px[(i * 4) % len(px)]), "level": "NORMAL", "starts_at": (h + timedelta(hours=i)).isoformat()}
        for i in range(48)
    ]
    coord._weather_forecast = [
        {
            "datetime": (h + timedelta(hours=i)).isoformat(),
            "temperature": float(ot[(i * 4) % len(ot)]),
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
        }
        for i in range(56)
    ]

    async def nf(*a, **k):
        return None

    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nf
    return hass, coord


def _expected_from_stored(stored: dict, hass: FakeHass, n_steps: int, start_time: datetime) -> tuple[dict[str, Any], dict[str, Any], np.ndarray | None]:
    """Independently derive expected OptimizationConfig, ThermalParameters, and power_caps_extra fields from stored + live HA state."""
    ec = ec_mod.EntryConfig.from_mapping(stored)
    want_oc = OptimizationConfig.from_mapping(stored)
    want_tp = ThermalParameters.from_config(stored)

    # Away setback derived directly from stored + live away_presence_entity state.
    away_ent = ec.away_presence_entity
    away_state_obj = hass.states.get(away_ent) if away_ent else None
    away_active = bool(stored.get(C.CONF_AWAY_ENABLED, False) and away_state_obj is not None and away_state_obj.state == "not_home")
    c_day = want_oc.comfort_temp_day
    c_night = want_oc.comfort_temp_night
    t_temp = want_oc.target_temp
    t_min = want_oc.min_temp
    t_max = want_oc.max_temp
    dhw_min = want_tp.dhw_min_temp
    dhw_cons = want_tp.dhw_daily_consumption
    if away_active:
        away_t = float(stored.get(C.CONF_AWAY_TEMPERATURE, C.DEFAULT_AWAY_TEMPERATURE))
        c_day = min(c_day, away_t)
        c_night = min(c_night, away_t)
        t_temp = min(t_temp, away_t)
        t_min = min(t_min, away_t)
        dhw_min = min(dhw_min, away_mod.DEFAULT_AWAY_DHW_MIN_TEMP)
        dhw_cons = 0.0

    # Tariff derived from stored (fresh month -> threshold is inf when enabled, 0.0 when disabled).
    tariff = CapacityTariff(
        enabled=ec.peak_tariff_enabled,
        price_per_kw=ec.peak_tariff_price_per_kw,
        peaks_averaged=int(ec.peak_tariff_peaks_averaged),
        window_minutes=int(ec.peak_tariff_window_minutes),
        months=peak_tariff_months(ec.peak_tariff_months),
        peak_hours=peak_tariff_hours(ec.peak_tariff_hours),
        weekdays_only=ec.peak_tariff_weekdays_only,
        distinct_days=ec.peak_tariff_distinct_days,
        offpeak_factor=ec.peak_tariff_offpeak_factor,
    )
    exp_peak_price = tariff.marginal_price_per_kw
    exp_peak_thresh = float("inf")

    # PV export price: live entity overrides static config if readable as float.
    pv_exp = ec.pv_export_price
    if ec.pv_export_price_entity:
        st_exp = hass.states.get(ec.pv_export_price_entity)
        if st_exp is not None:
            try:
                pv_exp = float(st_exp.state)
            except (TypeError, ValueError):
                pass

    # Baseline house load from live house_power - heat_pump_power.
    hp_kw = 0.0
    if ec.heat_pump_power_entity and (st_hp := hass.states.get(ec.heat_pump_power_entity)) is not None:
        try:
            hp_kw = float(st_hp.state)
        except (TypeError, ValueError):
            hp_kw = 0.0
    house_kw = None
    if ec.house_power_entity and (st_h := hass.states.get(ec.house_power_entity)) is not None:
        try:
            house_kw = float(st_h.state)
        except (TypeError, ValueError):
            house_kw = None
    exp_baseline = np.zeros(n_steps, dtype=float) if house_kw is None else np.full(n_steps, max(0.0, house_kw - hp_kw), dtype=float)

    # Duty switch unlatched & leg minimums (fresh unlearned DutySwitchLearner).
    ds_fields = DutySwitchLearner().config_fields()
    exp_oc = {
        f.name: getattr(want_oc, f.name)
        for f in fields(want_oc)
        if f.name not in SKIP_OC_RUNTIME
    }
    exp_oc.update({
        "comfort_temp_day": c_day,
        "comfort_temp_night": c_night,
        "target_temp": t_temp,
        "min_temp": t_min,
        "max_temp": t_max,
        "peak_price_per_kw": exp_peak_price,
        "peak_threshold_kw": exp_peak_thresh,
        "peak_window_minutes": tariff.window_minutes,
        "peak_count": tariff.peaks_averaged,
        "peak_distinct_days": tariff.distinct_days,
        "peak_months": tariff.months,
        "peak_hours": tariff.peak_hours,
        "peak_weekdays_only": tariff.weekdays_only,
        "peak_offpeak_factor": tariff.offpeak_factor,
        "pv_export_price": pv_exp,
        "baseline_load_kw": exp_baseline,
        "duty_switch_unlatched": ds_fields["duty_switch_unlatched"],
        "mode_leg_dhw_min_minutes": ec.mode_leg_dhw_min_minutes,
        "mode_leg_heat_min_minutes": ec.mode_leg_heat_min_minutes,
        "serves_duty_legs": want_oc.serves_duty_legs,
    })

    exp_tp = {
        f: getattr(want_tp, f)
        for f in want_tp.__dataclass_fields__
        if not f.startswith("_") and f not in RUNTIME_TP
    }
    exp_tp["dhw_min_temp"] = dhw_min
    exp_tp["dhw_daily_consumption"] = dhw_cons

    # Expected power_caps_extra derived from stored quiet/silent/fuse config.
    fuse_kw = ec.fuse_kw() if ec.fuse_guard_enabled else None
    fuse_caps = None if fuse_kw is None else np.clip(fuse_kw - exp_baseline, 0.0, None)
    quiet = quiet_windows.compose_with_silent(
        fuse_caps,
        stored,
        hass.states.get,
        start_time,
        n_steps,
        0.25,
        want_tp.max_electrical_power,
        optimizer_active=True,
    )
    return exp_oc, exp_tp, quiet.caps


def _values_equal(got: Any, want: Any) -> bool:
    if isinstance(got, np.ndarray) or isinstance(want, np.ndarray):
        if got is None or want is None:
            return got is want
        ga, wa = np.asarray(got, float), np.asarray(want, float)
        return ga.shape == wa.shape and bool(np.allclose(ga, wa, equal_nan=True, rtol=1e-9, atol=1e-9))
    if isinstance(got, float) and isinstance(want, float):
        if np.isinf(got) and np.isinf(want):
            return (got > 0) == (want > 0)
        if np.isnan(got) and np.isnan(want):
            return True
    return repr(got) == repr(want)


def check_copy_filter_self_test() -> dict[str, Any]:
    """Prove dict(EntryConfig.from_mapping({'totally_unused_fake_key': 123, ...})) does NOT mark it read."""
    log: set[str] = set()
    cf = CopyFilter(log)
    real_gi = ec_mod.EntryConfig.__getitem__
    real_ks = ec_mod.EntryConfig.keys
    real_it = ec_mod.EntryConfig.__iter__
    real_itms = ec_mod.EntryConfig.items
    real_vals = ec_mod.EntryConfig.values

    def tr_ks(self):
        cf.on_keys(self, list(real_it(self)), sys._getframe(1).f_code)
        return real_ks(self)

    def tr_gi(self, k):
        cf.on_getitem(self, k, sys._getframe(1).f_code)
        return real_gi(self, k)

    def tr_itms(self):
        cf.in_view += 1
        try:
            return list(real_itms(self))
        finally:
            cf.in_view -= 1

    def tr_vals(self):
        cf.in_view += 1
        try:
            return list(real_vals(self))
        finally:
            cf.in_view -= 1

    ec_mod.EntryConfig.keys = tr_ks
    ec_mod.EntryConfig.__getitem__ = tr_gi
    ec_mod.EntryConfig.items = tr_itms
    ec_mod.EntryConfig.values = tr_vals
    try:
        ec = ec_mod.EntryConfig.from_mapping({"totally_unused_fake_key": 123, C.CONF_DHW_TANK_VOLUME: 200.0})
        _ = dict(ec)
        _ = {**ec}
        _ = list(ec.items())
        _ = list(ec.values())
        _ = list(iter(ec))
        cf.flush()
        after_copies = sorted(log)
        _ = ec[C.CONF_DHW_TANK_VOLUME]
        cf.flush()
        after_real_read = sorted(log)
    finally:
        ec_mod.EntryConfig.keys = real_ks
        ec_mod.EntryConfig.__getitem__ = real_gi
        ec_mod.EntryConfig.items = real_itms
        ec_mod.EntryConfig.values = real_vals
    ok = (after_copies == []) and (after_real_read == [C.CONF_DHW_TANK_VOLUME])
    return {"ok": ok, "after_copies": after_copies, "after_real_read": after_real_read}


def proof(
    stored: dict,
    given: dict,
    climate: str = "winter_cold",
    price: str = "winter_typical",
    *,
    coord_fault: str | None = None,
) -> dict:
    unknown = sorted(set(stored) - KNOWN)
    seen: list[tuple[str, Any]] = []
    read_keys: set[str] = set()
    cf = CopyFilter(read_keys)

    real_rip = cm._run_in_process
    real_getaddr = ec_mod.EntryConfig.__getattribute__
    real_getitem = ec_mod.EntryConfig.__getitem__
    real_get = ec_mod.EntryConfig.get
    real_contains = ec_mod.EntryConfig.__contains__
    real_keys = ec_mod.EntryConfig.keys
    real_iter = ec_mod.EntryConfig.__iter__
    real_items = ec_mod.EntryConfig.items
    real_values = ec_mod.EntryConfig.values
    real_fm = ec_mod.EntryConfig.from_mapping.__func__

    # Coordinator-internal hooks for planted fault controls (where ec_diff == []).
    real_solve_bands = away_mod.solve_bands
    real_compose = quiet_windows.compose_with_silent
    real_tariff_fields = solve_record.tariff_fields
    real_planner_fields = duty_switch.planner_fields
    real_pv_export = cm.HeatPumpOptimizerCoordinator._pv_export_price

    cm._run_in_process = lambda fn, args, cancelled=None: (seen.append((fn.__name__, args)), fn(*args))[1]
    tracking = {"on": True}

    def tr_attr(self, name):
        if tracking["on"] and name in EC_FIELDS:
            read_keys.add(name)
        return real_getaddr(self, name)

    def tr_keys(self):
        if tracking["on"]:
            cf.on_keys(self, list(real_iter(self)), sys._getframe(1).f_code)
        return real_keys(self)

    def tr_getitem(self, key):
        suppressed = False
        if tracking["on"]:
            suppressed = cf.on_getitem(self, key, sys._getframe(1).f_code)
        if suppressed:
            cf.suppress_raw += 1
        try:
            return real_getitem(self, key)
        finally:
            if suppressed:
                cf.suppress_raw -= 1

    def tr_get(self, key, default=None):
        if tracking["on"] and cf.in_view == 0 and isinstance(key, str):
            read_keys.add(key)
        return real_get(self, key, default)

    def tr_contains(self, key):
        if tracking["on"] and cf.in_view == 0 and isinstance(key, str):
            read_keys.add(key)
        return real_contains(self, key)

    def tr_items(self):
        if tracking["on"]:
            cf.in_view += 1
            cf.suppress_raw += 1
            try:
                return list(real_items(self))
            finally:
                cf.suppress_raw -= 1
                cf.in_view -= 1
        return real_items(self)

    def tr_values(self):
        if tracking["on"]:
            cf.in_view += 1
            cf.suppress_raw += 1
            try:
                return list(real_values(self))
            finally:
                cf.suppress_raw -= 1
                cf.in_view -= 1
        return real_values(self)

    def tr_fm(cls, merged):
        tracking["on"] = False
        try:
            return real_fm(cls, merged)
        finally:
            tracking["on"] = True

    ec_mod.EntryConfig.__getattribute__ = tr_attr
    ec_mod.EntryConfig.__getitem__ = tr_getitem
    ec_mod.EntryConfig.get = tr_get
    ec_mod.EntryConfig.__contains__ = tr_contains
    ec_mod.EntryConfig.keys = tr_keys
    ec_mod.EntryConfig.items = tr_items
    ec_mod.EntryConfig.values = tr_values
    ec_mod.EntryConfig.from_mapping = classmethod(tr_fm)

    if coord_fault == "drop_away_day":
        away_mod.solve_bands = lambda oc, tp, st=None, wb=(): real_solve_bands(oc, tp, None, wb)
    elif coord_fault == "drop_quiet_silent_cap":
        quiet_windows.compose_with_silent = lambda *a, **kw: quiet_windows.QuietCompose(None, None, None, False, None)
    elif coord_fault == "drop_peak_tariff":
        solve_record.tariff_fields = lambda tariff, thresh, today=None: {**real_tariff_fields(tariff, thresh, today), "peak_price_per_kw": 0.0, "peak_threshold_kw": 0.0}
    elif coord_fault == "drop_pv_export_price":
        cm.HeatPumpOptimizerCoordinator._pv_export_price = lambda self: 0.0
    elif coord_fault == "drop_mode_leg_heat_min":
        duty_switch.planner_fields = lambda coord, cfg: {**real_planner_fields(coord, cfg), "mode_leg_heat_min_minutes": 0.0}

    asked: set[str] = set()
    ec_diff: list[str] = []
    hass = None
    try:
        hass, coord = make_hass_and_coord(given, climate, price)
        orig_get_state = hass.states.get
        hass.states.get = lambda e: (asked.add(e), orig_get_state(e))[1]

        tracking["on"] = False
        eff_raw = dict(coord.effective_config.raw)
        tracking["on"] = True
        ec_diff = sorted(
            k for k in set(stored) | set(eff_raw)
            if k in KNOWN and repr(eff_raw.get(k, "<MISSING>")) != repr(stored.get(k, "<MISSING>"))
        )
        object.__setattr__(coord.effective_config, "raw", TrackedRaw(eff_raw, cf))

        async def go():
            for k in range(3):
                dt_util.freeze(NOW + timedelta(minutes=30 * k))
                await coord._async_update_data()

        asyncio.run(go())
        cf.flush()
    finally:
        cm._run_in_process = real_rip
        ec_mod.EntryConfig.__getattribute__ = real_getaddr
        ec_mod.EntryConfig.__getitem__ = real_getitem
        ec_mod.EntryConfig.get = real_get
        ec_mod.EntryConfig.__contains__ = real_contains
        ec_mod.EntryConfig.keys = real_keys
        ec_mod.EntryConfig.items = real_items
        ec_mod.EntryConfig.values = real_values
        ec_mod.EntryConfig.from_mapping = classmethod(real_fm)
        away_mod.solve_bands = real_solve_bands
        quiet_windows.compose_with_silent = real_compose
        solve_record.tariff_fields = real_tariff_fields
        duty_switch.planner_fields = real_planner_fields
        cm.HeatPumpOptimizerCoordinator._pv_export_price = real_pv_export
        dt_util.freeze(None)

    tp_diff = []
    oc_diff = []
    cap_diff = False
    solves = [a for n, a in seen if n == "optimize_in_process"]
    if solves and hass is not None:
        opt, inputs = solves[0][0], solves[0][1]
        par = opt.model.params
        got_oc = opt.config
        n_steps = len(inputs.forecast.prices)
        start_time = inputs.start_time
        exp_oc, exp_tp, exp_caps = _expected_from_stored(stored, hass, n_steps, start_time)
        tp_diff = sorted(f for f, want in exp_tp.items() if not _values_equal(getattr(par, f, None), want))
        oc_diff = sorted(f for f, want in exp_oc.items() if not _values_equal(getattr(got_oc, f, None), want))
        got_caps = inputs.limits.power_caps_extra
        cap_diff = not _values_equal(got_caps, exp_caps)

    ents = _extract_entities(stored)
    unread_ents = sorted(k for k, ids in ents.items() if any(e not in asked for e in ids))
    unread_stored = sorted(k for k in stored if k in KNOWN and k != "name" and k not in read_keys)
    # Refuse on ANY defect including unread entities (incl. list-valued keys) and unread stored keys.
    refused = bool(unknown or ec_diff or tp_diff or oc_diff or cap_diff or unread_ents or unread_stored)
    return {
        "refused": refused,
        "unknown": unknown,
        "ec_diff": ec_diff,
        "tp_diff": tp_diff,
        "oc_diff": oc_diff,
        "cap_diff": cap_diff,
        "unread_ents": unread_ents,
        "unread_stored_count": len(unread_stored),
        "unread_stored": unread_stored,
        "read_keys_count": len(read_keys),
        "disqualified_levels": sorted(set(unread_ents) | set(unread_stored)),
    }


def main():
    print("=== COPY-FILTER SELF-TEST ===")
    cf_res = check_copy_filter_self_test()
    print(json.dumps(cf_res))
    assert cf_res["ok"], f"CopyFilter self-test failed: {cf_res}"

    data = json.loads(Path(sys.argv[1]).read_text())
    rows = data["houses"]
    _, _, spec = M.load_population()
    base, _ = gen3.gate_switches_by_forms(gen3.config(rows[1], spec, apply_sizing=True, use_day=True))
    full_cfg = {
        **base,
        C.CONF_COMPRESSOR_MODULATION: "on_off",
        C.CONF_PUMP_DUTY_MODE: "control",
        C.CONF_SPACE_SETPOINT_UNIT: "return",
        C.CONF_GRID_FEE_MODE: "rules",
        C.CONF_GRID_FEE_RULES: "06:00-10:00 = 1.5",
        C.CONF_PEAK_TARIFF_ENABLED: True,
        C.CONF_PEAK_TARIFF_PRICE: 60.0,
        C.CONF_AWAY_ENABLED: True,
        C.CONF_AWAY_TEMPERATURE: 17.0,
        C.CONF_AWAY_PRESENCE_ENTITY: "person.matrix_away",
        C.CONF_QUIET_OFF_WINDOWS: "06:00-09:00",
        C.CONF_PV_ENABLED: True,
        C.CONF_PV_PEAK_KW: 5.0,
        C.CONF_PV_EXPORT_PRICE: 0.3,
        C.CONF_PV_FORECAST_ENTITIES: ["sensor.matrix_pv_forecast_1"],
    }
    quiet_cfg = {
        **{k: v for k, v in full_cfg.items() if k != C.CONF_QUIET_OFF_WINDOWS},
        C.CONF_QUIET_SILENT_WINDOWS: "00:00-09:00,22:00-24:00",
        C.CONF_SILENT_MODE_FRACTION: 0.6,
        C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.matrix_heat_pump_capacity_limited",
    }

    print("\n=== BASELINE FULL HOUSE (check oc_diff=[], tp_diff=[], cap_diff=False) ===")
    base_res = proof(full_cfg, full_cfg)
    print(json.dumps({k: v for k, v in base_res.items() if k not in ("unread_stored", "disqualified_levels")}))
    print(f"  unread_stored ({base_res['unread_stored_count']}): {base_res['unread_stored'][:25]}")
    print(f"  unread_ents ({len(base_res['unread_ents'])}): {base_res['unread_ents']}")

    print("\n=== CLEAN MINIMAL HOUSE (no dead optional entities) ===")
    min_cfg = {
        "name": "Clean Minimal",
        C.CONF_PRICE_SOURCE: "entity",
        C.CONF_PRICE_ENTITY: "sensor.matrix_price",
        C.CONF_WEATHER_ENTITY: "weather.matrix_home",
        C.CONF_INDOOR_TEMP_ENTITY: "sensor.matrix_indoor_temp",
        C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.matrix_outdoor_temp",
        C.CONF_DHW_ENABLED: False,
        C.CONF_HEAT_PUMP_MAX_POWER: 6.0,
        C.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.2,
    }
    min_res = proof(min_cfg, min_cfg)
    print(json.dumps(min_res))

    print("\n=== COORDINATOR-INTERNAL DROP CONTROLS (ec_diff MUST be [] and refused MUST be True) ===")
    coord_controls = [
        ("coord_drops_away_day", full_cfg, "drop_away_day"),
        ("coord_drops_quiet_silent_cap", quiet_cfg, "drop_quiet_silent_cap"),
        ("coord_drops_peak_tariff", full_cfg, "drop_peak_tariff"),
        ("coord_drops_pv_export_price", full_cfg, "drop_pv_export_price"),
        ("coord_drops_mode_leg_heat_min", full_cfg, "drop_mode_leg_heat_min"),
    ]
    coord_ok = True
    for name, cfg_c, fault in coord_controls:
        res = proof(cfg_c, cfg_c, coord_fault=fault)
        ok_one = res["refused"] and res["ec_diff"] == [] and (res["oc_diff"] or res["tp_diff"] or res["cap_diff"])
        coord_ok = coord_ok and bool(ok_one)
        print(
            f"  {name:32s} refused={res['refused']} ec_diff={res['ec_diff']} "
            f"tp_diff={res['tp_diff']} oc_diff={res['oc_diff']} cap_diff={res['cap_diff']}"
        )

    print("\n=== UNREAD LIST-VALUED ENTITY CONTROL (ec_diff MUST be [] and caught in unread_ents) ===")
    list_cfg = {**min_cfg, C.CONF_PV_FORECAST_ENTITIES: ["sensor.matrix_pv_forecast_unused"], C.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.matrix_room_unused"]}
    list_res = proof(list_cfg, list_cfg)
    list_ok = (
        list_res["refused"]
        and list_res["ec_diff"] == []
        and C.CONF_PV_FORECAST_ENTITIES in list_res["unread_ents"]
    )
    print(f"  unread_list_entities             refused={list_res['refused']} ec_diff={list_res['ec_diff']} unread_ents={list_res['unread_ents']}")

    print("\n=== ROUND-2 PLANTED CONTROLS (given != stored; all must refuse) ===")
    controls = [
        ("wrapped", {"config": full_cfg}, {"config": full_cfg}),
        ("dhw_tank_volume_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_DHW_TANK_VOLUME}),
        ("compressor_modulation_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_COMPRESSOR_MODULATION}),
        ("pump_duty_mode_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_PUMP_DUTY_MODE}),
        ("space_setpoint_unit_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_SPACE_SETPOINT_UNIT}),
        ("grid_fee_mode_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_GRID_FEE_MODE}),
        ("peak_tariff_price_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_PEAK_TARIFF_PRICE}),
        ("special_day_away_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_AWAY_ENABLED}),
        ("special_day_quiet_off_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_QUIET_OFF_WINDOWS}),
        ("special_day_grid_rules_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_GRID_FEE_RULES}),
        ("special_day_pv_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_PV_ENABLED}),
        ("special_day_peak_lost", full_cfg, {k: v for k, v in full_cfg.items() if k != C.CONF_PEAK_TARIFF_ENABLED}),
    ]
    r2_ok = True
    for name, s, g in controls:
        res = proof(s, g)
        r2_ok = r2_ok and res["refused"]
        print(f"  {name:32s} refused={res['refused']} unknown={res['unknown']} ec_diff={res['ec_diff']} tp_diff={res['tp_diff']} oc_diff={res['oc_diff']} cap_diff={res['cap_diff']}")

    print(f"\nSUMMARY: copy_filter_ok={cf_res['ok']} baseline_clean_fields={(base_res['oc_diff'] == [] and base_res['tp_diff'] == [] and not base_res['cap_diff'])} coord_controls_ok={coord_ok} list_entity_ok={list_ok} r2_controls_ok={r2_ok}")


if __name__ == "__main__":
    main()
