"""verify-D10-2: D10-s2-02. A persistent notice restored at a start (raised before it, as Home Assistant reloads it) on an entry whose
feature is OFF: notices still up after N full input cycles, and every clear_issue call naming it. Own matrix: disinfection off with the
tank absent / at 48 C / at 61 C (another heat source), hot water off altogether, power entity removed; controls: disinfection ON with
the tank at 61 C (must clear), frequency control set back to observe (must clear).
Run from the repo root: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D10-2/v_feature_off.py
Expected: exact. Machine: linux x86_64, 4 CPU.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import asyncio, logging, sys, time, traceback
from unittest import mock
P0, T0 = time.process_time(), time.thread_time()
sys.path[:0] = ["tests", "custom_components"]; logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import coordinator as cm, const as c, issues, legionella
import golden
N = 12
base = {**golden.coordinator_scenarios()["coord_dhw"], "indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor", c.CONF_DHW_LEGIONELLA_ENABLED: True, c.CONF_POWER_ENTITY: "sensor.power"}
U, R, C, F = "dhw_legionella_unverified", "dhw_legionella_unreachable", "cop_degradation", "freq_watchdog"
full = {"n": 0, "err": set()}
SEQ = iter(range(99))
async def arm(issue, over, tank=None, latch=False):
    eid = f"arm{next(SEQ)}"     # the stub's Store outlives a hass: one id per arm, or a stored last_cycle leaks into the next
    hass = FakeHass(); hass.issues = []
    for e, v in (("sensor.indoor","21"),("sensor.outdoor","-3"),("sensor.power","2.0")): hass.states.set(e, FakeState(v, attributes={"unit_of_measurement":"kW"} if "power" in e else {"unit_of_measurement":"°C"}))
    hass.states.set("number.hz", FakeState("40", attributes={"min":20,"max":90,"unit_of_measurement":"Hz"}))
    cfg = {**base, **over}
    if tank is not None:
        cfg["dhw_temp_entity"] = "sensor.tank"; hass.states.set("sensor.tank", FakeState(str(tank), attributes={"unit_of_measurement":"°C"}))
    cfg = {k: v for k, v in cfg.items() if v is not None}
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=eid))
    coord._freq_fallback = latch
    await coord._legionella.async_load()
    issues.set_issue(hass, issue, True, persistent=True, entry_id=eid)
    issues._HOLDERS.clear()                      # a restart: the registry keeps the row, this process has no holder
    calls = []; real = issues.clear_issue
    def spy(h, i, e=None): calls.append(i); return real(h, i, e)
    import heatpump_optimizer.legionella_notices as ln
    with mock.patch.object(issues,"clear_issue",spy), mock.patch.object(legionella,"clear_issue",spy), mock.patch.object(ln,"clear_issue",spy):
        for _ in range(N):
            await coord._update_current_state()
            await coord._legionella.async_track_cycle(tank)
            coord._observe_frequency()
            coord._thermal_learning._learn_cop() if hasattr(coord, "_thermal_learning") else None
        from datetime import timedelta
        from homeassistant.util import dt as dt_util
        t0 = dt_util.now().replace(minute=0, second=0, microsecond=0)
        coord._prices = [{"total": 0.6 + 0.04*(h%12), "starts_at": (t0+timedelta(hours=h)).isoformat(), "level":"NORMAL"} for h in range(36)]
        coord._weather_forecast = [{"datetime": (t0+timedelta(hours=h)).isoformat(), "temperature": -3.0, "wind_speed":3.0, "precipitation":0.0, "humidity":85.0} for h in range(48)]
        async def offline(*a, **k): return None
        coord._fetch_tibber_prices = coord._fetch_weather_forecast = offline
        try: await coord._async_update_data(); full["n"] += 1       # the whole production cycle too
        except Exception as x: full["err"].add(f"{type(x).__name__}: {x}"[:140])
    return any(i[1] == issue for i in hass.issues), calls.count(issue)
async def main():
    off = {c.CONF_DHW_LEGIONELLA_ENABLED: False}
    M = {"unverified|disinf off,no tank": (U, off), "unverified|disinf off,tank 48": (U, off, 48.0), "unreachable|disinf off,no tank": (R, off), "unreachable|disinf off,tank 48": (R, off, 48.0),
         "unreachable|disinf off,tank 61": (R, off, 61.0), "unverified|hot water off": (U, {c.CONF_DHW_ENABLED: False}), "unreachable|hot water off": (R, {c.CONF_DHW_ENABLED: False}), "cop|power entity removed": (C, {c.CONF_POWER_ENTITY: None}),
         "CONTROL unreachable|disinf on,tank 61": (R, {}, 61.0), "CONTROL freq|back to observe": (F, {c.CONF_COMPRESSOR_FREQ_ENTITY:"number.hz", c.CONF_FREQ_CONTROL_MODE: c.FREQ_MODE_OBSERVE}, None, True)}
    res = {k: await arm(*v) for k, v in M.items()}
    for k, (up, n) in res.items(): print(f"{k:42s} still up={up} clear calls={n}")
    ids = {k.split("|")[0] for k, (up, _) in res.items() if up and "CONTROL" not in k}
    print(f"RESULT notices_stale_after_feature_off={len(ids)} count\nRESULT arms_stale={sum(up for k,(up,_) in res.items() if 'CONTROL' not in k)} of 8\nRESULT controls_left={sum(up for k,(up,_) in res.items() if 'CONTROL' in k)} count")
    print("full production cycles run:", full["n"], "errors:", full["err"])
    print(f"RESULT thread_factor={(time.process_time()-P0)/(time.thread_time()-T0):.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load")
asyncio.run(main())
