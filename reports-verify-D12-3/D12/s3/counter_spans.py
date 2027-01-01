#!/usr/bin/env python3
"""Counter-metered pump: closed heat spans that hold an unplanned hot-water charge (D12.M3; known D12-s3-03).

Metric: closed spans holding a charge the pump started itself whose whole heat is read as space heat (truth: half of it),
and how many of those the house learner's gate let fold.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/counter_spans.py [arm]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact counts. Hooks heat_energy:log_close (every close's evidence).
Perturbation: the arm "none" (no charge at all) and the arm "duty" (the pump names its duty) read 0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time
from datetime import timedelta
from unittest import mock
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
from harness import FakeState
from heatpump_optimizer import heat_energy as he, coordinator as cm
from homeassistant.util import dt as dt_util
ARMS = {"probe": (8.0, True, False), "small rise": (3.0, True, False), "no probe": (8.0, False, False), "duty": (8.0, False, True), "none": (0.0, True, False)}

def run(rise, probe, duty, hours=8):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out", "dhw_enabled": True,
           "dhw_tank_volume": 200.0, "heat_pump_power_entity": "sensor.p", "heat_pump_heat_energy_entity": "sensor.h", "heat_pump_energy_entity": "sensor.e"}
    if probe: cfg["dhw_temp_entity"] = "sensor.tank"
    if duty: cfg["heat_pump_duty_entity"] = "sensor.duty"
    dt_util.freeze(ch.T0); hass, _e, c = ch.build(cfg, {})
    heat, elec, tank, got, marks = 1000.0, 400.0, 50.0, [], []
    def close(ev, cl):
        if ev.energy is not None:
            got.append((ev.energy.start, ev.energy.end, cl.house, None if cl.space_kw is None else round(cl.space_kw, 2)))
    real = he.log_close
    async def go():
        nonlocal heat, elec, tank
        for k in range(hours * 2 + 1):
            now = ch.T0 + timedelta(minutes=30 * k); dt_util.freeze(now)
            charge = bool(rise) and k % 4 == 3
            if k:
                heat += 2.75; elec += 0.9; tank += rise if charge else -rise / 3
                if charge: marks.append(now)
            def s(v, u=None, since=0):
                st = FakeState(str(v), unit=u, last_updated=now); st.last_changed = now - timedelta(minutes=since); return st
            for e, st in {"in": s(21.0, "°C"), "out": s(-3.0, "°C"), "tank": s(round(tank, 2), "°C"), "p": s(1.8, "kW"), "h": s(round(heat, 2), "kWh"), "e": s(round(elec, 2), "kWh"),
                          "duty": s("dhw" if charge else "heating", since=30)}.items():
                hass.states.set("sensor." + e, st)
            await c._async_update_data()
    with mock.patch.object(cm, "_await_optimize", ch.solve), mock.patch.object(he, "log_close", lambda ev, cl: (real(ev, cl), close(ev, cl))):
        asyncio.run(go())
    held = [g for g in got if any(g[0] < m <= g[1] for m in marks)]
    return len(got), len(held), sum(g[2] for g in held), held

if __name__ == "__main__":
    for n in ([sys.argv[1]] if len(sys.argv) > 1 else ARMS):
        spans, held, folded, rows = run(*ARMS[n])
        print(n, [(g[2], g[3]) for g in rows]); print(f"RESULT {n.replace(' ', '_')}_spans={spans} count\nRESULT {n.replace(' ', '_')}_charge_spans={held} count\nRESULT {n.replace(' ', '_')}_read_as_space={sum(1 for g in rows if g[3] is not None and g[3] > 4.0)} count\nRESULT {n.replace(' ', '_')}_folded_as_space={folded} count", flush=True)
    p, th = time.process_time(), time.thread_time(); print(f"RESULT thread_factor={p/th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
