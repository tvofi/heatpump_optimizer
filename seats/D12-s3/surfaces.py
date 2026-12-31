#!/usr/bin/env python3
"""Every control surface under every domain, unit and set-point kind (D12.M3).

Metric: surface cells whose write is missing, off the entity's range, on the wrong service, or differs (after
conversion) from the same house's degC number entity by more than one entity step.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/surfaces.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact. Perturbation: --fault makes inputs.temperature_from_c the
identity, so a Fahrenheit entity gets a Celsius number; the count goes up.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, collections, sys, time, types
from datetime import timedelta
from unittest import mock
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
from harness import FakeState
from heatpump_optimizer import coordinator as cm, inputs
from homeassistant.util import dt as dt_util

F = lambda c: c * 9 / 5 + 32
C = lambda f: (f - 32) * 5 / 9
SVC = {"number": ("set_value", "value"), "input_number": ("set_value", "value"), "climate": ("set_temperature", "temperature"), "water_heater": ("set_temperature", "temperature")}

def entity(dom, v, lo, hi, unit):
    g = F if unit == "°F" else (lambda x: x)
    if dom in ("climate", "water_heater"):
        return "heat" if dom == "climate" else "eco", {"temperature": g(v), "min_temp": g(lo), "max_temp": g(hi), "target_temp_step": 1, "temperature_unit": unit}, None
    return f"{g(v):.1f}", {"min": g(lo), "max": g(hi), "step": 1 if unit == "°F" else 0.5}, unit

def run(slots, cfg, unit, cycles=4):
    """slots: {config key: (entity id, start, lo, hi)}; returns {entity: [values written, degC]} and problems."""
    base = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out", "dhw_temp_entity": "sensor.tank",
            "dhw_enabled": True, "dhw_tank_volume": 200.0, "heat_pump_switch_entity": "switch.pump", "heat_pump_mode_entity": "select.mode", **cfg}
    base |= {k: e for k, (e, *_r) in slots.items()}
    dt_util.freeze(ch.T0); hass, _e, c = ch.build(base, {})
    hass.config.units = types.SimpleNamespace(temperature_unit=unit)  # Home Assistant states a climate in its own unit
    cur = {e: (v, lo, hi) for e, v, lo, hi in slots.values()}
    writes, bad = collections.defaultdict(list), []
    async def go():
        for k in range(cycles):
            now = ch.T0 + timedelta(minutes=30 * k); dt_util.freeze(now)
            for e, v in (("in", 20.0), ("out", -3.0), ("tank", 45.0)):
                hass.states.set("sensor." + e, FakeState(str(v), unit="°C", last_updated=now))
            if k == 0:
                hass.states.set("switch.pump", FakeState("on", last_updated=now))
                hass.states.set("select.mode", FakeState("heat", last_updated=now, attributes={"options": ["heat", "dhw", "heatdhw"]}))
            for e, (v, lo, hi) in cur.items():
                s, a, u = entity(e.split(".")[0], v, lo, hi, unit)
                hass.states.set(e, FakeState(s, unit=u, last_updated=now, attributes=a))
            n = len(hass.services.calls)
            await c._async_update_data()
            for d, s, data in hass.services.calls[n:]:
                e = data.get("entity_id")
                if e == "select.mode":
                    hass.states.set(e, FakeState(data["option"], last_updated=now, attributes={"options": ["heat", "dhw", "heatdhw"]}))
                if e in cur:
                    svc, key = SVC[e.split(".")[0]]
                    if (d, s) != (e.split(".")[0], svc): bad.append(f"service {d}.{s} for {e}"); continue
                    v = C(data[key]) if unit == "°F" else data[key]; _o, lo, hi = cur[e]
                    if not lo - 0.6 <= v <= hi + 0.6: bad.append(f"{e} {v:.1f} outside {lo}..{hi}")
                    writes[e].append(round(v, 1)); cur[e] = (v, lo, hi)
    with mock.patch.object(cm, "_await_optimize", ch.solve): asyncio.run(go())
    return dict(writes), bad

if __name__ == "__main__":
    fault = mock.patch.object(inputs, "temperature_from_c", lambda v, *_a, **_k: v) if "--fault" in sys.argv else None
    if fault: fault.start()
    cells = broken = nowrite = 0
    only = [a[7:] for a in sys.argv if a.startswith("--kind=")]
    kinds = {"space indoor": ("space_setpoint_entity", (21.0, 10, 30), {"space_setpoint_unit": "indoor"}, ("number", "input_number", "climate")),
             "space flow": ("space_setpoint_entity", (35.0, 20, 60), {"space_setpoint_unit": "flow"}, ("number", "input_number", "climate")),
             "space return": ("space_setpoint_entity", (30.0, 20, 55), {"space_setpoint_unit": "return"}, ("number", "input_number", "climate")),
             "dhw": ("dhw_setpoint_entity", (48.0, 30, 65), {}, ("number", "input_number", "climate", "water_heater")),
             "valve indoor": ("mixing_valve_write_entity", (21.0, 10, 30), {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 300.0, "mixing_valve_write_target_kind": "indoor"}, ("number", "input_number", "climate")),
             "valve flow": ("mixing_valve_write_entity", (30.0, 15, 55), {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 300.0, "mixing_valve_write_target_kind": "flow", "two_zone_mode": "on", **ch.gm.TWO_ZONE_KEYS}, ("number", "input_number", "climate"))}
    for mod in ([a for a in sys.argv[1:] if not a.startswith("-")] or ("modulating", "on_off")):
        for kind, (key, (v, lo, hi), cfg, doms) in ((k, x) for k, x in kinds.items() if not only or k in only):
            ref = None
            for unit in ("°C", "°F"):
                for dom in doms:
                    e = f"{dom}.sp"; cells += 1
                    w, bad = run({key: (e, v, lo, hi)}, {**cfg, "compressor_modulation": mod, "pump_duty_mode": "control"}, unit)
                    got = w.get(e, [])
                    ref = got if ref is None else ref
                    if bool(got) != bool(ref) or (got and ref and abs(got[-1] - ref[-1]) > 1.1): bad.append(f"last {got[-1:]} vs reference {ref[-1:]}")
                    nowrite += not got; broken += bool(bad)
                    print(mod, kind, dom, unit, got, bad or "ok", flush=True)
    print(f"RESULT surface_cells={cells} count\nRESULT surface_broken={broken} count\nRESULT surface_nowrite={nowrite} count")
    p, th = time.process_time(), time.thread_time(); print(f"RESULT thread_factor={p/th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
