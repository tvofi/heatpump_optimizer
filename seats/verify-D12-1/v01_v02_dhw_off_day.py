"""D12-s1-01 and D12-s1-02, verifier's own harness (V2/V3). Shares no code with the finder's.

Metric 01: over one followed 24 h day (hourly real coordinator refreshes, dhw_enabled false,
pump_duty_mode control), hours in which the hot-water set-point entity stands at a value other
than the owner's own 50 degC, its minimum, and -- through a simple 200 L tank the PUMP heats by
that set-point (5 K hysteresis, 6 kWh/day of draws) -- hours the tank is under 40 degC.
Metric 02: entity set-points of 35..65 degC (5 K steps) at which the repair
dhw_setpoint_below_disinfection stands after one refresh with dhw_enabled false.
Perturbations (in memory): 01 desired() returns dhw_setpoint None, 02 _dhw gets no entity, while dhw_enabled is false.
Null: duty control off / observe; entity unmapped.
Run (root of the measured tree): PYTHONPATH=tests/hastub:tests:custom_components python3 v01_v02_dhw_off_day.py <part>
  parts: cold mild severe (-20 degC, 12 kWh/day drawn) cold-fixed mild-fixed severe-fixed null repair   (independent; run side by side)
Expected: counts, tolerance 0; immune to box load.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, dataclasses, itertools, math, sys, time
sys.path[:0] = ["tests", "custom_components"]
from datetime import datetime, timedelta, timezone
from unittest import mock
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as C, open_meteo as OM, pump_arbiter as A, setpoint_check as SC

T0 = datetime(2026, 1, 20, 0, 0, tzinfo=timezone.utc)
SP = "number.pump_dhw"
ids = itertools.count()


class NoNet:
    def get(self, *a, **k): raise OSError("no network")
    def post(self, *a, **k): raise OSError("no network")


def price(h): return 0.5 + 0.9 * (7 <= h % 24 < 10) + 1.1 * (17 <= h % 24 < 21) + 0.02 * (h % 5)


def cfg(**x):
    return {"tibber_token": "x", "price_source": "entity", "price_entity": "sensor.price",
            "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out",
            "target_temperature": 21.0, "min_temperature": 19.5, "max_temperature": 22.5,
            "space_setpoint_entity": "number.pump_space", "space_setpoint_unit": "indoor",
            "dhw_enabled": False, "dhw_setpoint_entity": SP, "dhw_temp_entity": "sensor.tank",
            "pump_duty_mode": "control", **x}


DRAW = 1.0


def day(conf, out_mean, hours=24, sp0=50.0):
    hass = FakeHass()
    num = {SP: sp0, "number.pump_space": 21.0}
    log = []

    async def set_value(call):
        e = call.data["entity_id"]; e = e[0] if isinstance(e, list) else e
        num[e] = float(call.data["value"])
        if e == SP: log.append((h, num[e]))

    async def forecasts(call):
        now = dt_util.utcnow().replace(minute=0)
        return {"weather.home": {"forecast": [{"datetime": (now + timedelta(hours=i)).isoformat(),
                "temperature": out(i + now.hour), "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0} for i in range(48)]}}
    def out(i): return out_mean + 3 * math.sin(2 * math.pi * ((i % 24) - 9) / 24)
    hass.services.async_register("number", "set_value", set_value)
    hass.services.async_register("weather", "get_forecasts", forecasts)
    C.async_get_clientsession = OM.async_get_clientsession = lambda *a, **k: NoNet()
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(T0)
    entry = FakeEntry(data=dict(conf), entry_id=f"v{next(ids)}")
    co = C.HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = co
    tank, charging, rows = 50.0, False, []
    at = {"min": 5.0, "max": 65.0, "step": 1.0}
    raw = [{"start": (T0 + timedelta(hours=i)).isoformat(), "end": (T0 + timedelta(hours=i + 1)).isoformat(), "value": price(i)} for i in range(48)]

    async def go():
        nonlocal tank, charging
        global h
        for h in range(hours):
            now = T0 + timedelta(hours=h); dt_util.freeze(now)
            def s(e, v, unit=None, a=None):
                st = FakeState(str(v), unit=unit, attributes=a or {}, last_updated=now); st.last_changed = T0 - timedelta(days=1)
                hass.states.set(e, st)
            s("weather.home", "cloudy", a={"temperature": out(h), "temperature_unit": "°C", "wind_speed_unit": "m/s", "humidity": 80.0})
            s("sensor.price", price(h), "SEK/kWh", {"raw_today": raw[:24], "raw_tomorrow": raw[24:]})
            s("sensor.in", 21.0, "°C"); s("sensor.out", out(h), "°C"); s("sensor.tank", round(tank, 1), "°C")
            for e, v in num.items(): s(e, v, "°C", at)
            co.data = await co._async_update_data()
            for _ in range(12):  # 5-minute tank steps under the pump's own thermostat
                charging = tank < num[SP] if charging else tank < num[SP] - 5
                draw = {6: 1.5, 7: 1.5, 18: 1.0, 19: 1.0, 21: 1.0}.get(h, 0.0) * DRAW
                tank += ((5.0 if charging else 0.0) - draw - 0.06) / 12 / 0.2326
            rows.append((h, num[SP], round(tank, 1)))
    asyncio.run(go())
    hz = (co.data or {}).get("horizon") or {}
    return dict(log=log, rows=rows, hass=hass, status=co.data.get("optimization_status"), on=co._thermal_params.dhw_enabled,
                steps=len(hz.get("space_power") or []), space=round(sum(x or 0 for x in hz.get("space_power") or []), 1))


REAL_D, REAL_R = A.desired, SC._dhw
def fix_d(coord, inp, *a, **k):
    c = REAL_D(coord, inp, *a, **k)
    return c if inp.params.dhw_enabled else dataclasses.replace(c, dhw_setpoint=None) if dataclasses.is_dataclass(c) else c._replace(dhw_setpoint=None)
def fix_r(hass, config, params, *a, **k):
    return REAL_R(hass, config if params.dhw_enabled else {**config, "dhw_setpoint_entity": None}, params, *a, **k)


def show(name, d):
    v = [r[1] for r in d["rows"]]; t = [r[2] for r in d["rows"]]
    print(f"DETAIL {name} dhw_enabled={d['on']} status={d['status']} plan_steps={d['steps']} space={d['space']} writes={d['log']}")
    print(f"DETAIL {name} tank={t}")
    print(f"RESULT {name}_writes={len(d['log'])} count\nRESULT {name}_hours_off_owner_value={sum(x != 50 for x in v)} h"
          f"\nRESULT {name}_hours_at_or_below_30={sum(x <= 30 for x in v)} h\nRESULT {name}_min_setpoint={min(v)} degC"
          f"\nRESULT {name}_hours_tank_below_40={sum(x < 40 for x in t)} h\nRESULT {name}_min_tank={min(t)} degC")


def main(part):
    c0, t0 = time.process_time(), time.thread_time()
    global DRAW
    mean = -20.0 if "severe" in part else -12.0 if "cold" in part else 3.0
    DRAW = 2.0 if "severe" in part else 1.0
    if part in ("cold", "mild", "severe"): show(part, day(cfg(), mean))
    if part in ("cold-fixed", "mild-fixed", "severe-fixed"):
        with mock.patch.object(A, "desired", fix_d): show(part, day(cfg(), mean))
    if part == "null":
        for m in ("off", "observe"): print(f"RESULT null_duty_{m}_writes={len(day(cfg(pump_duty_mode=m), -12.0, 3)['log'])} count")
        c = cfg(); c.pop("dhw_setpoint_entity"); print(f"RESULT null_unmapped_writes={len(day(c, -12.0, 3)['log'])} count")
    if part == "repair":
        def stands(c, sp): return any("dhw_setpoint_below_disinfection" in str(i) for i in getattr(day(c, 3.0, 1, sp)["hass"], "issues", {}))
        pts = [35, 40, 45, 50, 55, 60, 65]
        off = cfg(pump_duty_mode="off")
        bare = {k: v for k, v in off.items() if k not in ("dhw_enabled", "dhw_temp_entity")}
        for n, c in (("explicit_off", off), ("never_configured", bare), ("hot_water_on", {**off, "dhw_enabled": True})):
            hit = [p for p in pts if stands(c, float(p))]; print(f"RESULT repair_{n}={len(hit)} of {len(pts)} at {hit}")
        with mock.patch.object(SC, "_dhw", fix_r):
            print(f"RESULT repair_perturbed={sum(stands(off, float(p)) for p in pts)} of {len(pts)}")
        c = dict(off); c.pop("dhw_setpoint_entity"); print(f"RESULT repair_null_unmapped={int(stands(c, 35.0))}")
    print(f"RESULT thread_factor={(time.process_time()-c0)/max(1e-9, time.thread_time()-t0):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
