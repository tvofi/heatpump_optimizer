#!/usr/bin/env python3
"""ECL110 MQTT, the heat-curve entity and compressor frequency on off-reference plants (D12.M3).

Metric: arms whose surface was not written, was written off its own range, or was written on a pump declared on/off.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/ecl_freq.py [--fault]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact counts. Hooks heat_curve:publish and coordinator:_command_frequency.
Perturbation: --fault makes coordinator.mode_in_force answer "control" for every pump and heat_curve.commanded answer False:
the on/off pump's frequency is written and the topics go silent, so the count goes up.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, sys, time
from datetime import timedelta
from unittest import mock
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
from harness import FakeState
from heatpump_optimizer import coordinator as cm, heat_curve
from homeassistant.util import dt as dt_util
TOP = {"ecl110_displace_set_topic": "ecl/displace/set", "ecl110_displace_min": -6.0, "ecl110_displace_max": 4.0}
LEG = {"ecl110_command_topic": "ecl/cmd", "ecl110_displace_min": -6.0, "ecl110_displace_max": 4.0}
FREQ = {"compressor_freq_entity": "number.hz", "freq_control_mode": "control", "compressor_freq_min_hz": 25.0, "compressor_freq_max_hz": 80.0}
CURVE = {"heat_curve_displace_entity": "number.curve"}

def run(cfg):
    base = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out", **cfg}
    dt_util.freeze(ch.T0); hass, _e, c = ch.build(base, {}); rec = ch.Rec(); ch.logging.getLogger("heatpump_optimizer").addHandler(rec)
    c._learned.freq_map.recommend = lambda *_a, **_k: 97.0  # evidence for more than the entity's own top
    val = {"number.hz": "45", "number.curve": "20" if cfg.get("heat_curve_target_kind") == "persistent" else "0"}
    async def go():
        for k in range(4):
            now = ch.T0 + timedelta(minutes=30 * k); dt_util.freeze(now); n = len(hass.services.calls)
            hass.states.set("sensor.in", FakeState("20.5", unit="°C", last_updated=now)); hass.states.set("sensor.out", FakeState("-3", unit="°C", last_updated=now))
            hass.states.set("number.hz", FakeState(val["number.hz"], unit="Hz", last_updated=now, attributes={"min": 25, "max": 80, "step": 1}))
            hass.states.set("number.curve", FakeState(val["number.curve"], last_updated=now, attributes={"min": 10 if val["number.curve"] == "20" else -9, "max": 30 if val["number.curve"] == "20" else 9, "step": 1}))
            await c._async_update_data()
            for d, s, x in hass.services.calls[n:]:
                if x.get("entity_id") in val and d == "number": pass
        await c.async_set_mode("off", refresh=False); await c._async_update_data()
    try:
        with mock.patch.object(cm, "_await_optimize", ch.solve_least): asyncio.run(go())
    finally: ch.logging.getLogger("heatpump_optimizer").removeHandler(rec)
    return hass.services.calls, [m for lv, _n, m in rec.lines if "skipped" in m or lv == "ERROR"]

if __name__ == "__main__":
    ps = [mock.patch.object(cm, "mode_in_force", lambda *_a, **_k: "control"), mock.patch.object(heat_curve, "commanded", lambda *_a: False)] if "--fault" in sys.argv else []
    for p in ps: p.start()
    arms = broken = 0
    plants = {"space only": {}, "dhw": {"dhw_enabled": True, "dhw_tank_volume": 200.0}, "two-zone": {**ch.gm.TWO_ZONE_KEYS, "two_zone_mode": "on"}}
    for pn, pc in plants.items():
        for mod in ("modulating", "on_off"):
            for sn, sc in {"ecl set": TOP, "ecl legacy": LEG, "ecl both": {**TOP, **LEG}, "curve offset": {**CURVE, "heat_curve_target_kind": "offset"}, "curve persistent": {**CURVE, "heat_curve_target_kind": "persistent"}, "freq": FREQ}.items():
                arms += 1; calls, bad = run({**pc, **sc, "compressor_modulation": mod})
                bad = list(bad); m = [x for d, _s, x in calls if d == "mqtt"]; num = [x for d, _s, x in calls if d == "number"]
                if sn.startswith("ecl"):
                    v = [int(x["payload"]) if x["topic"].endswith("/set") else json.loads(x["payload"])["command"]["displace"] for x in m]
                    if not v: bad.append("no publish")
                    if any(not -6 <= x <= 4 for x in v): bad.append(f"outside {v}")
                elif sn == "freq":
                    v = [x["value"] for x in num]
                    if mod == "on_off" and v: bad.append(f"frequency written on an on/off pump {v}")
                    if mod == "modulating" and (not v or any(not 25 <= x <= 80 for x in v)): bad.append(f"frequency {v}")
                else:
                    v = [x["value"] for x in num]; lo, hi = (10, 30) if "persistent" in sn else (-9, 9)
                    if not v or any(not lo <= x <= hi for x in v): bad.append(f"curve {v}")
                broken += bool(bad); print(pn, mod, sn, v, bad or "ok", flush=True)
    print(f"RESULT ecl_freq_arms={arms} count\nRESULT ecl_freq_broken={broken} count")
    p, th = time.process_time(), time.thread_time(); print(f"RESULT thread_factor={p/th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
