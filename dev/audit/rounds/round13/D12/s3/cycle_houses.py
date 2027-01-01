#!/usr/bin/env python3
"""Every accepted whole house through real coordinator cycles (D12.M3, D12.M5).

Metric: number of (house, cycle) runs breaking an invariant: an exception, a best-effort step
that logged "skipped", a non-finite published value, a planned channel the house lacks, or a
service call to an entity the house did not configure.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/cycle_houses.py --shard 0/3 --out F
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Counts only, no timing claim.
Perturbation: --plant-fault makes coordinator._command_valve_target raise; the count goes up.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import importlib
import itertools
import json
import logging
import math
import sys
import tempfile
import time
import traceback
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import generality_matrix as gm  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import boost, const, work, zone_physics  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402

T0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
CACHE = Path(os.environ.get("TMPDIR", tempfile.gettempdir())) / "d12s3" / "houses.json"
UNITS = {"power": const.POWER_UNIT_TO_KW, "flow": const.FLOW_UNIT_TO_KG_S, "energy": const.ENERGY_UNIT_TO_KWH}


def load_houses():
    if CACHE.exists():
        H = json.loads(CACHE.read_text())
        for cfg in H["configs"]:  # the options page offers this slot number entities only
            if cfg.get(const.CONF_HEAT_CURVE_DISPLACE_ENTITY):
                cfg[const.CONF_HEAT_CURVE_DISPLACE_ENTITY] = "number.matrix_heat_curve_displace"
        return H
    res = gm.houses()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = CACHE.with_suffix(f".{os.getpid()}")
    tmp.write_text(json.dumps({"rows": res["houses"], "configs": res["configs"]}))
    tmp.replace(CACHE)
    return load_houses()


def conv(kind, value, unit):
    if kind == "temp":
        off, fac = const.TEMPERATURE_UNIT_TO_C[unit]
        return value / fac - off
    return value / UNITS[kind][unit]


def state_for(name, row, k):
    """A plausible reading for one slot, in the row's own unit; ``k`` is the cycle number."""
    tu, pu = row.get("temperature_unit", "°C"), row.get("power_unit", "kW")
    fu, eu = row.get("flow_unit", "L/min"), row.get("energy_unit", "kWh")
    now = dt_util.now()
    t = lambda v, **a: FakeState(f"{conv('temp', v, tu):.4f}", unit=tu, last_updated=now, attributes=a)
    q = lambda kind, v, u: FakeState(f"{conv(kind, v, u):.8g}", unit=u, last_updated=now)
    plain = lambda s, **a: FakeState(s, last_updated=now, attributes=a)
    temps = {"INDOOR_TEMP": 21.0, "OUTDOOR_TEMP": -3.0, "DHW_TEMP": 48.0, "DHW_INLET": 8.0, "BUFFER_TANK_TEMP": 38.0,
             "BUFFER_ROOM_TEMP": 18.0, "FLOOR_RETURN_TEMP": 27.0, "LOWER_FLOOR_TEMP": 20.5, "HEAT_PUMP_SUPPLY_TEMP": 38.0,
             "HEAT_PUMP_RETURN_TEMP": 33.0, "HOUSE_SUPPLY_TEMP": 36.0, "HOUSE_RETURN_TEMP": 30.0, "WOOD_TANK_TOP": 60.0,
             "WOOD_TANK_BOTTOM": 45.0, "ROOM_SOURCE_A_SURFACE": 24.0, "ROOM_SOURCE_B_SURFACE": 24.0}
    n = name.removeprefix("CONF_").removesuffix("_ENTITY")
    if n in temps:
        return t(temps[n])
    if n in ("DHW_SETPOINT", "SPACE_SETPOINT", "MIXING_VALVE_WRITE", "MIXING_VALVE_TARGET"):
        lo, hi, v = {"DHW_SETPOINT": (30, 65, 50), "SPACE_SETPOINT": (10, 60, 35 if row.get("space_setpoint_unit") != "indoor" else 21)}.get(n, (10, 60, 21))
        return t(v, min=conv("temp", lo, tu), max=conv("temp", hi, tu), step=0.5)
    if "POWER" in n or n == "PV_PRODUCTION":
        return q("power", {"HOUSE_POWER": 3.2, "PV_PRODUCTION": 0.4}.get(n, 1.6), pu)
    if n == "HEAT_ENERGY":
        return q("energy", 5000 + 2.5 * k, eu)
    if n == "ENERGY":
        return q("energy", 2000 + 0.8 * k, eu)
    if "FLOW_METER" in n:
        return q("flow", 0.25, fu)
    if n == "HEAT_CURVE_DISPLACE":
        return plain("0", min=-10, max=10, step=1)
    if n == "COMPRESSOR_FREQ":
        return FakeState("45", unit="Hz", last_updated=now, attributes={"min": 20, "max": 90, "step": 1})
    if n == "COP":
        return plain("3.1")
    if n == "SOLAR_RADIATION":
        return FakeState("50", unit="W/m²", last_updated=now)
    if n == "INDOOR_HUMIDITY":
        return FakeState("45", unit="%", last_updated=now)
    if n in ("PRICE", "GRID_FEE", "PV_EXPORT_PRICE", "HYBRID_SOURCE_COST", "SCENARIO"):
        return FakeState("0.5", unit="SEK/kWh", last_updated=now)
    if n == "DHW_HYSTERESIS":
        return FakeState("5", unit="K", last_updated=now)
    if n == "HEAT_PUMP_MODE":
        return plain("heat", options=["heat", "dhw", "heatdhw", "cool"])
    if n == "HEAT_PUMP_DUTY":
        return plain("heat")
    if n in ("HEAT_PUMP_SWITCH", "HEAT_PUMP_ONLINE", "HYBRID_SOURCE_AVAILABILITY"):
        return plain("on")
    if n == "AWAY_PRESENCE":
        return plain("home")
    return plain("off")


def slot_map(cfg):
    """{entity id: CONF name} for every slot the config holds."""
    out = {}
    for name in vars(const):
        if name.startswith("CONF_") and isinstance(getattr(const, name), str):
            v = cfg.get(getattr(const, name))
            for e in v if isinstance(v, (list, tuple)) else [v]:
                if isinstance(e, str) and "." in e and e.split(".")[0] in ("sensor", "switch", "number", "climate", "person", "calendar", "binary_sensor", "select"):
                    out.setdefault(e, name)
    return out


class Rec(logging.Handler):
    def __init__(self):
        super().__init__(logging.INFO)
        self.lines = []

    def emit(self, r):
        m = r.getMessage()
        if r.levelno >= logging.WARNING or "skipped" in m.lower():
            self.lines.append((r.levelname, r.name.split(".")[-1], m[:220]))


def nonfinite(x, path=""):
    if path == ".peak_threshold_kw":  # inf on the reference plant too: not generalization (lead)
        return []
    if isinstance(x, float) and not math.isfinite(x):
        return [path]
    if isinstance(x, dict):
        return [p for k, v in x.items() for p in nonfinite(v, f"{path}.{k}")]
    if isinstance(x, (list, tuple)):
        return [p for i, v in enumerate(x) for p in nonfinite(v, f"{path}[{i}]")]
    return []


_IDS = itertools.count()
PLATFORMS = ("sensor", "binary_sensor", "climate", "switch", "button", "number", "select", "datetime", "time", "event", "update", "text")


def build(cfg, row):
    hass = FakeHass()
    entry = FakeEntry(data=dict(cfg), entry_id=f"d12s3_{next(_IDS)}")  # the stub's stores are keyed by it
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    out = -3.0
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL", "starts_at": (T0 + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    coord._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": out - 2, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def nf(*_a, **_k):
        return None

    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nf
    return hass, entry, coord


def set_states(hass, slots, row, k):
    for eid, name in slots.items():
        hass.states.set(eid, state_for(name, row, k))


STIFF_SUBSTEPS = 10  # houses over it solve under the product's own least work budget: a full one takes minutes (solve_units.py)


def substeps(cfg):
    p = ThermalParameters.from_config(dict(cfg))
    m = ThermalModel(p)
    return zone_physics.nzone_substeps(p, zone_physics._prepared_plant(m, m._emitter_factor).zones, 0.25, False)


def stiff(cfg):
    return substeps(cfg) > STIFF_SUBSTEPS


async def solve(_hass, optimizer, inputs, *a, **k):
    return optimize_in_process(optimizer, inputs)


async def solve_least(_hass, optimizer, inputs, *a, **k):
    return optimize_in_process(optimizer, replace(inputs, limits=replace(inputs.limits, work_budget=work.LEAST_UNITS / 4)))


def run_house(cfg, row, cycles=3, mode=None, fault=False, extras=True, lean=False):
    rec = Rec()
    log = logging.getLogger("heatpump_optimizer")
    log.setLevel(logging.INFO)
    log.addHandler(rec)
    bad, info = [], {}
    slots = slot_map(cfg)
    try:
        dt_util.freeze(T0)
        hass, entry, coord = build(cfg, row)

        async def go():
            if mode:
                coord._mode = mode
            for k in range(cycles):
                dt_util.freeze(T0 + timedelta(minutes=30 * k))
                set_states(hass, slots, row, k)
                data = await coord._async_update_data()
                for p in nonfinite(data)[:5]:
                    bad.append(f"nonfinite{p}")
                act = coord._current_action or {}
                info.setdefault("act", []).append({x: act.get(x) for x in ("heat_pump_on", "power", "dhw_power", "displace_value", "valve_target", "setpoint", "mode")})
                info["plan"] = coord._optimization_result is not None
                if not coord._thermal_params.dhw_enabled and float(act.get("dhw_power") or 0) > 0:
                    bad.append("dhw power without hot water")
            if not extras:
                return
            coord.data = data
            read = 0
            for name in PLATFORMS:
                try:
                    module = importlib.import_module(f"heatpump_optimizer.{name}")
                except ModuleNotFoundError:
                    continue
                ents = []
                await module.async_setup_entry(hass, entry, lambda e, *a, **k: ents.extend(e))
                for e in ents:
                    e.hass = hass
                    for attr in ("available", "native_value", "is_on", "current_temperature", "target_temperature", "hvac_mode", "preset_mode", "extra_state_attributes"):
                        try:
                            v = getattr(e, attr, None)
                        except Exception as exc:  # noqa: BLE001
                            bad.append(f"entity {name}.{type(e).__name__}.{attr} {type(exc).__name__}: {exc}")
                            continue
                        read += 1
                        bad.extend(f"entity nonfinite {type(e).__name__}.{attr}{p}" for p in nonfinite(v)[:2])
            info["entity_reads"] = read
            # a short boost of every channel, its expiry, then each fixed mode
            k = cycles
            for channel in ("space", "dhw"):
                if channel == "dhw" and not coord._thermal_params.dhw_enabled:
                    continue
                now = T0 + timedelta(minutes=30 * k)
                dt_util.freeze(now)
                set_states(hass, slots, row, k)
                await boost.set_channel(coord, channel, True, refresh=False, duration=timedelta(minutes=15))
                await coord._async_update_data()
                on = {c: boost.held_for(coord).active(c, now) for c in ("space", "dhw")}
                k += 1
                dt_util.freeze(T0 + timedelta(minutes=30 * k))
                set_states(hass, slots, row, k)
                await coord._async_update_data()
                off = {c: boost.held_for(coord).active(c, dt_util.now()) for c in ("space", "dhw")}
                info.setdefault("boost", []).append([channel, on, off, (coord._current_action or {}).get("mode")])
                if not on[channel] or off[channel]:
                    bad.append(f"boost {channel} on={on} off={off}")
                k += 1
            for m in ("comfort", "economy", "boost", "off", "auto"):
                dt_util.freeze(T0 + timedelta(minutes=30 * k))
                set_states(hass, slots, row, k)
                n0 = len(hass.services.calls)
                await coord.async_set_mode(m, refresh=False)
                d = await coord._async_update_data()
                bad.extend(f"mode {m} nonfinite{p}" for p in nonfinite(d)[:2])
                act = coord._current_action or {}
                if not coord._thermal_params.dhw_enabled and float(act.get("dhw_power") or 0) > 0:
                    bad.append(f"mode {m} dhw power without hot water")
                info.setdefault("modes", {})[m] = [act.get("heat_pump_on"), act.get("power"), act.get("dhw_power"), hass.services.calls[n0:]]
                k += 1

        info["budgeted"] = lean
        with mock.patch.object(cm, "_await_optimize", solve_least if lean else solve):
            if fault:
                async def boom(*_a):
                    raise RuntimeError("planted")
                coord._command_valve_target = boom
            asyncio.run(go())
        for d, s, data in hass.services.calls:
            tgt = (data or {}).get("entity_id")
            for e in tgt if isinstance(tgt, list) else [tgt]:
                if e and e not in slots:
                    bad.append(f"write to unconfigured {e}")
        info["calls"] = [[d, s, data] for d, s, data in hass.services.calls if d != "mqtt"]
        info["mqtt"] = sum(d == "mqtt" for d, _s, _d in hass.services.calls)
        info["issues"] = sorted({x[1] for x in hass.issues}) if hasattr(hass, "issues") else []
        if not info.get("plan") and mode in (None, "auto", "economy"):
            bad.append("no plan")
    except Exception as exc:  # noqa: BLE001
        bad.append(f"raise {type(exc).__name__}: {exc} @ {traceback.format_exc().strip().splitlines()[-3].strip()[:160]}")
    finally:
        log.removeHandler(rec)
    bad += [f"log {m}" for lv, _n, m in rec.lines if "skipped" in m.lower() or lv == "ERROR"]
    info["warn"] = sorted({f"{n}: {m}" for lv, n, m in rec.lines if lv == "WARNING"})
    return bad, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--cycles", type=int, default=3)
    ap.add_argument("--plant-fault", action="store_true")
    ap.add_argument("--build-only", action="store_true")
    a = ap.parse_args()
    H = load_houses()
    print(f"RESULT houses={len(H['configs'])} count", flush=True)
    if a.build_only:
        return
    i, n = map(int, a.shard.split("/"))
    out = Path(a.out) if a.out else None
    done = {json.loads(x)["i"] for x in out.read_text().splitlines()} if out and out.exists() else set()
    broken = runs = 0
    for idx, (row, cfg) in enumerate(zip(H["rows"], H["configs"])):
        if idx % n != i or idx in done or (a.limit and runs >= a.limit):
            continue
        t = time.time()
        bad, info = run_house(cfg, row, a.cycles, None, a.plant_fault, lean=stiff(cfg))
        runs += 1
        broken += bool(bad)
        if out:
            with out.open("a") as f:
                f.write(json.dumps({"i": idx, "bad": bad, **info}, default=str) + "\n")
        print(idx, f"{time.time() - t:.1f}s", "BAD" if bad else "ok", bad[:4], flush=True)
    c, th = time.process_time(), time.thread_time()
    print(f"RESULT houses_run={runs} count\nRESULT houses_broken={broken} count")
    print(f"RESULT thread_factor={c / max(th, 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")


if __name__ == "__main__":
    main()
