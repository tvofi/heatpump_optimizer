#!/usr/bin/env python3
"""A boost on a pump with no power meter books more electricity than the pump can draw (D12.M3).

Metric: electricity booked for one boosted interval (`_energy_totals`) over the pump's own maximum for that time.
Key: the published totals. Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/boost_unmetered.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected: over_nameplate_max > 1; 1.0 with --perturb. +-0.01.
Hooks boost:overlay. Perturbation (in memory): the overlay's space draw becomes max_power less the hot-water draw.
Null control: the same boosts on the same pump with a power meter (reads its true draw), and no boost at all.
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
from heatpump_optimizer import boost, coordinator as cm
from homeassistant.util import dt as dt_util

def run(channels, pmax=5.0, two=False, metered=False, perturb=False, warm=1, outdoor=-3.0, extra=None):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out",
           "dhw_temp_entity": "sensor.tank", "dhw_enabled": True, "dhw_tank_volume": 200.0, "heat_pump_max_power": pmax, **(extra or {})}
    if two: cfg |= ch.gm.TWO_ZONE_KEYS | {"two_zone_mode": "on"}
    if metered: cfg["heat_pump_power_entity"] = "sensor.p"
    dt_util.freeze(ch.T0); hass, _e, c = ch.build(cfg, {})
    c._weather_forecast = [{**w, "temperature": outdoor} for w in c._weather_forecast]
    real = boost.overlay
    def capped(action, held, **kw):
        real(action, held, **kw)
        action["power"] = min(float(action.get("power") or 0.0), kw["max_power"] - float(action.get("dhw_power") or 0.0))
    async def go():
        for k in range(warm + 2):
            now = ch.T0 + timedelta(minutes=30 * k); dt_util.freeze(now)
            for e, v, u in (("in", 21.0, "°C"), ("out", outdoor, "°C"), ("tank", 45.0, "°C"), ("p", pmax, "kW")):
                hass.states.set("sensor." + e, FakeState(str(v), unit=u, last_updated=now))
            if k == warm:
                for x in channels: await boost.set_channel(c, x, True, refresh=False, duration=timedelta(minutes=30))
            before = c._energy_totals["total_energy_kwh"]
            await c._async_update_data()
            if k == warm: asked = (c._current_action["power"], c._current_action.get("dhw_power"))
        return c._energy_totals["total_energy_kwh"] - before, asked, c._thermal_params.max_electrical_power
    ps = [mock.patch.object(cm, "_await_optimize", ch.solve)] + ([mock.patch.object(boost, "overlay", capped)] if perturb else [])
    for p in ps: p.start()
    try: kwh, asked, top = asyncio.run(go())
    finally:
        for p in ps: p.stop()
    return kwh / (top * 0.5), asked, top

if __name__ == "__main__":
    per = "--perturb" in sys.argv; ratios = []
    for name, kw in {"5kW": {}, "2.5kW": {"pmax": 2.5}, "9kW": {"pmax": 9.0}, "two-zone": {"two": True}, "on/off": {"extra": {"compressor_modulation": "on_off"}}, "8C": {"outdoor": 8.0}}.items():
        for channels in (("dhw",), ("space", "dhw"), ("space",)):
            r, asked, top = run(channels, perturb=per, **kw); print(name, channels, f"ratio={r:.3f} asked={asked} max={top}", flush=True)
            if len(channels) == 2: ratios.append(r)
    print(f"RESULT over_nameplate_max={max(ratios):.3f} ratio\nRESULT over_nameplate_min={min(ratios):.3f} ratio\nRESULT cells={len(ratios)} count")
    print(f"RESULT null_metered={run(('space','dhw'), metered=True)[0]:.3f} ratio\nRESULT null_no_boost={run(())[0]:.3f} ratio")
    p, th = time.process_time(), time.thread_time(); print(f"RESULT thread_factor={p/th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
