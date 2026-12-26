"""Round 2 spike: full effective-config + read-access proof (Point 2).

Checks:
(a) Every stored key is declared (CONF_* or "name").
(b) coord.effective_config.raw matches stored (value-for-value; catches non-ThermalParameters
    settings like compressor_modulation, pump_duty_mode, space_setpoint_unit, grid_fee_mode,
    peak_tariff_price_per_kw, and special days).
(c) OptimizationConfig and ThermalParameters handed to optimize_in_process match stored
    (except the five live sensor fields).
(d) Tracks which EntryConfig fields and raw mapping keys are actually read during init + 3 cycles
    (ignoring EntryConfig.from_mapping's own construction pass) and which mapped entities are read.

Planted controls must all be refused.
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
import gen2  # noqa: E402
import generality_matrix as M  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const as C, coordinator as cm, entry_config as ec_mod, grid_fee  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402
from profiles import prices, weather  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
KNOWN = {v for k, v in vars(C).items() if k.startswith("CONF_") and isinstance(v, str)} | {"name"}
RUNTIME_TP = {
    "dhw_inlet_current",
    "defrost_derate",
    "ambient_humidity",
    "dhw_hourly_draw_pattern",
    "buffer_room_current",
}
EC_FIELDS = {f.name for f in fields(ec_mod.EntryConfig) if f.name != "raw"}


class TrackedRaw(Mapping):
    """Wraps EntryConfig.raw to record every runtime mapping read."""

    def __init__(self, data: Mapping[str, Any], log: set[str]):
        self._data = dict(data)
        self._log = log

    def __getitem__(self, key: str) -> Any:
        self._log.add(key)
        return self._data[key]

    def get(self, key: str, default: Any = None) -> Any:
        self._log.add(key)
        return self._data.get(key, default)

    def __contains__(self, key: object) -> bool:
        if isinstance(key, str):
            self._log.add(key)
        return key in self._data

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


def make_hass_and_coord(cfg: dict, climate: str = "winter_cold", price: str = "winter_typical"):
    dt_util.freeze(NOW)
    hass = FakeHass()
    ot, _, _, _ = (np.asarray(x, float) for x in weather(climate, datetime(2026, 1, 15)))
    px = np.asarray(prices(price, datetime(2026, 1, 15)), float)
    away_on = bool(cfg.get(C.CONF_AWAY_ENABLED, False))
    for key, ent in cfg.items():
        if key.endswith(("_entity", "_entities", "_sensor")) or (
            isinstance(ent, str) and "." in ent and ent.split(".")[0] in ("sensor", "switch", "number", "person", "calendar", "select")
        ):
            for e in ([ent] if isinstance(ent, str) else ent or []):
                hass.states.set(e, FakeState(_value(key, away_on=away_on) if "outdoor" not in key else f"{ot[24]:.1f}", unit=_unit(key)))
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


def proof(stored: dict, given: dict, climate: str = "winter_cold", price: str = "winter_typical") -> dict:
    unknown = sorted(set(stored) - KNOWN)
    seen: list[tuple[str, Any]] = []
    read_keys: set[str] = set()
    real_rip = cm._run_in_process
    real_getaddr = ec_mod.EntryConfig.__getattribute__
    real_getitem = ec_mod.EntryConfig.__getitem__
    real_get = ec_mod.EntryConfig.get
    real_contains = ec_mod.EntryConfig.__contains__

    cm._run_in_process = lambda fn, args, cancelled=None: (seen.append((fn.__name__, args)), fn(*args))[1]
    tracking = {"on": True}

    def tr_attr(self, name):
        if tracking["on"] and name in EC_FIELDS:
            read_keys.add(name)
        return real_getaddr(self, name)

    def tr_getitem(self, key):
        if tracking["on"] and isinstance(key, str):
            read_keys.add(key)
        return real_getitem(self, key)

    def tr_get(self, key, default=None):
        if tracking["on"] and isinstance(key, str):
            read_keys.add(key)
        return real_get(self, key, default)

    def tr_contains(self, key):
        if tracking["on"] and isinstance(key, str):
            read_keys.add(key)
        return real_contains(self, key)

    ec_mod.EntryConfig.__getattribute__ = tr_attr
    ec_mod.EntryConfig.__getitem__ = tr_getitem
    ec_mod.EntryConfig.get = tr_get
    ec_mod.EntryConfig.__contains__ = tr_contains
    # Track reads of config keys inside parsers invoked from raw dict too.
    real_fm = ec_mod.EntryConfig.from_mapping.__func__

    def tr_fm(cls, merged):
        tracking["on"] = False
        try:
            obj = real_fm(cls, merged)
        finally:
            tracking["on"] = True
        return obj

    ec_mod.EntryConfig.from_mapping = classmethod(tr_fm)
    try:
        hass, coord = make_hass_and_coord(given, climate, price)
        asked: set[str] = set()
        orig_get_state = hass.states.get
        hass.states.get = lambda e: (asked.add(e), orig_get_state(e))[1]

        # Compare coordinator's effective config raw mapping with stored.
        eff_raw = dict(coord.effective_config.raw)
        ec_diff = sorted(
            k for k in set(stored) | set(eff_raw)
            if k in KNOWN and repr(eff_raw.get(k, "<MISSING>")) != repr(stored.get(k, "<MISSING>"))
        )

        # Wrap raw in TrackedRaw to also catch direct .raw reads.
        object.__setattr__(coord.effective_config, "raw", TrackedRaw(eff_raw, read_keys))

        async def go():
            for k in range(3):
                dt_util.freeze(NOW + timedelta(minutes=30 * k))
                await coord._async_update_data()

        asyncio.run(go())
    finally:
        cm._run_in_process = real_rip
        ec_mod.EntryConfig.__getattribute__ = real_getaddr
        ec_mod.EntryConfig.__getitem__ = real_getitem
        ec_mod.EntryConfig.get = real_get
        ec_mod.EntryConfig.__contains__ = real_contains
        ec_mod.EntryConfig.from_mapping = classmethod(real_fm)
        dt_util.freeze(None)

    tp_diff = []
    oc_diff = []
    solves = [a for n, a in seen if n == "optimize_in_process"]
    if solves:
        opt = solves[0][0]
        par = next(getattr(opt, n).params for n in ("model", "thermal_model", "_model") if hasattr(opt, n))
        want_tp = ThermalParameters.from_config(stored)
        tp_diff = sorted(
            f for f in want_tp.__dataclass_fields__
            if not f.startswith("_") and f not in RUNTIME_TP and repr(getattr(par, f)) != repr(getattr(want_tp, f))
        )
        got_oc = getattr(opt, "config", None) or getattr(opt, "_config", None)
        if got_oc is not None:
            want_oc = OptimizationConfig.from_mapping(stored)
            # Compare shared config fields (horizon/interval are set by coordinator per solve).
            skip_oc = {"horizon_hours", "time_step_minutes", "cycling_cost", "power_caps_extra", "target_temp", "min_temp", "max_temp"}
            oc_diff = sorted(
                f.name for f in fields(want_oc)
                if f.name not in skip_oc and repr(getattr(got_oc, f.name, None)) != repr(getattr(want_oc, f.name, None))
            )

    ents = {k: e for k, e in stored.items() if isinstance(e, str) and "matrix" in e}
    unread_ents = sorted(k for k, e in ents.items() if e not in asked)
    unread_stored = sorted(k for k in stored if k in KNOWN and k != "name" and k not in read_keys)
    # Refuse if any unknown key, effective config mismatch, tp_diff, or oc_diff.
    refused = bool(unknown or ec_diff or tp_diff or oc_diff)
    return {
        "refused": refused,
        "unknown": unknown,
        "ec_diff": ec_diff,
        "tp_diff": tp_diff,
        "oc_diff": oc_diff,
        "unread_ents": unread_ents,
        "unread_stored_count": len(unread_stored),
        "unread_stored_sample": unread_stored[:15],
        "read_keys_count": len(read_keys),
    }


def main():
    data = json.loads(Path(sys.argv[1]).read_text())
    rows = data["houses"]
    _, _, spec = M.load_population()
    base = gen2.config(rows[1], spec, apply_sizing=True, use_day=True)
    # Pick a house with all five verdict-named settings explicitly present.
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
    }
    print("=== BASELINE FULL HOUSE ===")
    print(json.dumps(proof(full_cfg, full_cfg)))
    print("\n=== PLANTED CONTROLS (every one must have refused=True) ===")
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
    all_ok = True
    for name, s, g in controls:
        res = proof(s, g)
        all_ok = all_ok and res["refused"]
        print(f"  {name:30s} refused={res['refused']} unknown={res['unknown']} ec_diff={res['ec_diff']} tp_diff={res['tp_diff']} oc_diff={res['oc_diff']}")
    print(f"ALL CONTROLS REFUSED: {all_ok}")


if __name__ == "__main__":
    main()
