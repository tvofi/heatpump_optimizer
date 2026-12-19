"""Lens-2 harness for D17-k1-B4 (own metric, own builder).

Doc promise: docs/configuration.md:990-993 "A hot-water-only stretch lasts at most 90 minutes
(30 below -10 C outdoors), idle steps after it included, then *Heating + DHW* returns -- unless
the room is already at or above the step's planned room temperature"; strings.json
options.step.entities_pump.data_description.pump_duty_mode, same cap.
Oracle: sample the mode select's STATE (what the pump is told, as HA shows it) every minute;
over_cap_min = minutes the select has continuously read "DHW (Hot Water)" beyond the cap
(90, or 30 below -10 C) while, at that minute, the room is under the step's planned room
temperature (pump_arbiter._below_plan on the arbiter's own inputs -- the doc's condition).
Doc says over_cap_min == 0. Also printed: the plan step duty (pump_arbiter._planned_duty) at
the over-cap minutes, to attribute the cause.
Builder: own (real HeatPumpOptimizerCoordinator on FakeHass, real solve run inline, prices
and forecast injected, clock frozen per minute; _async_update_data every 30 min =
update_interval, pump_arbiter.apply every minute between, the select acknowledging writes).
Scenarios differ from the finder's: tank 20 C, window 13:30-15:00, two outdoor temps.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dtu
from heatpump_optimizer import coordinator as cm, pump_arbiter as pa, inputs as inp_mod

cm._run_in_process = lambda fn, a, _c=None: fn(*a)
# The reader's fallback clock is the wall clock; point it at the frozen HA clock.
inp_mod.InputReader._utcnow = lambda self: self._now() if callable(self._now) else dtu.utcnow()
if "--perturb" in sys.argv:  # sensitivity check: lease the SERVED duty (the fix the finding names)
    import types
    _orig_served, _since = pa._served, {}

    def _served_leased(coord, inp, duty, now):
        served = _orig_served(coord, inp, duty, now)
        sh = types.SimpleNamespace(dhw_since=_since.get(id(coord)))
        out = pa._leased(inp, sh, served, now)
        _since[id(coord)] = sh.dhw_since
        return out
    pa._served = _served_leased
T0 = datetime(2026, 2, 3, 11, 0, tzinfo=timezone.utc)
OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]


def build(t_out, room, n):
    hass = FakeHass()
    for k, v in {"sensor.indoor": room, "sensor.outdoor": str(t_out), "sensor.tank": "20.0",
                 "switch.hp": "on"}.items():
        hass.states.set(k, FakeState(v))
    hass.states.set("select.mode", FakeState("Heating", attributes={"options": OPTS}))
    hass.states.set("number.dhw_sp", FakeState("45", attributes={"min": 30, "max": 65}))
    hass.states.set("number.flow_sp", FakeState("35", attributes={"min": 20, "max": 60}))
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
           "outdoor_temp_entity": "sensor.outdoor", "two_zone_mode": "off",
           "pump_duty_mode": "control", "heat_pump_mode_entity": "select.mode",
           "dhw_setpoint_entity": "number.dhw_sp", "space_setpoint_entity": "number.flow_sp",
           "space_setpoint_unit": "flow", "heat_pump_switch_entity": "switch.hp",
           "dhw_enabled": True, "dhw_tank_volume": 250.0, "dhw_temp_entity": "sensor.tank",
           "dhw_windows": "13:30-15:00", "dhw_setpoint": 58.0, "dhw_min_temperature": 48.0}
    co = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"v2b4-{n}"))
    hour = T0.replace(minute=0)
    co._prices = [{"total": round(1.0 + 0.4 * ((h * 7) % 5) / 5, 3), "level": "NORMAL",
                   "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    co._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": t_out,
                             "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]

    async def nothing():
        return None
    co._fetch_tibber_prices = co._fetch_weather_forecast = co._fetch_solar_forecast = nothing

    async def ack(call):
        hass.states.set(call.data["entity_id"], FakeState(call.data["option"], attributes={"options": OPTS},
                                                          last_updated=dtu.utcnow()))
    hass.services.async_register("select", "select_option", ack)
    return hass, co


def walk(t_out, room, n, hours=5):
    hass, co = build(t_out, room, n)
    cap = pa.COLD_LEASE_MINUTES if t_out < pa.COLD_RAIL_C else pa.LEASE_MINUTES
    run, over, longest, duties = 0, 0, 0, {}

    async def go():
        nonlocal run, over, longest
        for m in range(hours * 60):
            now = T0 + timedelta(minutes=m)
            dtu.freeze(now)
            try:
                if m % 30 == 0:
                    await co._async_update_data()
                else:
                    await pa.apply(co, now)
                sel = hass.states.get("select.mode").state
                inputs = co.arbiter_inputs()
                below = pa._below_plan(inputs, inputs.plan, now)
                if sel == "DHW (Hot Water)":
                    run += 1
                    longest = max(longest, run)
                    if run > cap and below:
                        over += 1
                        d = pa._planned_duty(co, inputs, now)
                        duties[d] = duties.get(d, 0) + 1
                else:
                    run = 0
            finally:
                dtu.freeze(None)
    asyncio.run(go())
    return cap, longest, over, duties


for n, (t_out, room, tag) in enumerate([(-3.0, "16.5", "mild_below"), (-12.0, "17.0", "cold_below"),
                                         (-3.0, "23.0", "mild_above_control")]):
    cap, longest, over, duties = walk(t_out, room, n)
    print(f"RESULT {tag}: cap={cap:.0f} min longest_dhw_only={longest} min over_cap_below_plan={over} min "
          f"plan_duty_at_over={duties}")
