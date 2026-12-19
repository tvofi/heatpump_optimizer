"""D16 round 12, seat b: the coord_all_features write rig, copied from tests/plants.py (_r11ar_*).

Not a harness on its own: imported by b_value.py. Copied, not imported, because tests/plants.py
is not importable standalone. Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import itertools
import json
import sys
from datetime import datetime, timedelta

sys.path[:0] = ["tests/hastub", "tests", "custom_components"]

import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO, MODE_OFF  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402
from heatpump_optimizer.inputs import InputReader  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

T0 = datetime(2026, 1, 10, 6, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)
IDS = itertools.count()
TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]
BASE = {
    "select.pump_mode": "Heating + DHW", "number.dhw_set": "50", "number.water_set": "45",
    "switch.hp": "on", "number.freq": "70", "number.valve": "22", "switch.vvc": "on",
    "number.offset": "0", "switch.dis": "off",
    "mqtt:ecl110/displace/set": "0", "mqtt:ecl110/command": "0",
}


def window(start_h, end_h):
    def at(h):
        return dt_util.as_local(T0 + timedelta(hours=h)).strftime("%H:%M")
    return f"{at(start_h)}-{at(end_h)}"


def config(duty="control", windows=None, frost=False, **extra):
    return {
        **golden.coordinator_scenarios()["coord_all_features"],
        "dhw_setpoint": 50.0, "pump_duty_mode": duty,
        "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
        "heat_pump_switch_entity": "switch.hp",
        "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
        "vvc_pump_entity": "switch.vvc", "heat_curve_displace_entity": "number.offset",
        "ecl110_displace_set_topic": "ecl110/displace/set", "ecl110_command_topic": "ecl110/command",
        "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control",
        "dhw_windows": windows if windows is not None else window(2, 3),
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "frost_hold": frost,
        **extra,
    }


def states(base=BASE, tank=None):
    out = {
        "select.pump_mode": FakeState(base["select.pump_mode"], attributes={"options": list(TUYA)}),
        "number.dhw_set": FakeState(base["number.dhw_set"], attributes={"min": 40, "max": 63}),
        "number.water_set": FakeState(base["number.water_set"], attributes={"min": 25, "max": 63}),
        "switch.hp": FakeState(base["switch.hp"]),
        "number.freq": FakeState(base["number.freq"], attributes={"min": 20, "max": 90}),
        "number.valve": FakeState(base["number.valve"], attributes={"min": 15, "max": 30}),
        "switch.vvc": FakeState(base["switch.vvc"]),
        "number.offset": FakeState(base["number.offset"], unit="K", attributes={"min": -10, "max": 10, "step": 1}),
        "switch.dis": FakeState(base["switch.dis"]),
        "mqtt:ecl110/displace/set": FakeState(base["mqtt:ecl110/displace/set"]),
        "mqtt:ecl110/command": FakeState(base["mqtt:ecl110/command"]),
        "sensor.indoor": FakeState("21.0", unit="°C"),
        "sensor.outdoor": FakeState("-5.0", unit="°C"),
    }
    if tank is not None:
        out["sensor.tank"] = FakeState(str(tank), unit="°C")
    return out


def key(data):
    data = data or {}
    return data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)


def make_hass(base=BASE, tank=None):
    hass = FakeHass(states(base, tank))
    real = hass.services.async_call

    async def device(domain, service, data=None, **kw):
        out = await real(domain, service, data, **kw)
        if (data or {}).get("entity_id") == "switch.dis" and service in ("turn_on", "turn_off"):
            hass.states.get("switch.dis").state = "on" if service == "turn_on" else "off"
        return out
    hass.services.async_call = device
    return hass


def settle(hass):
    calls = list(hass.services.calls)
    for _domain, service, data in calls:
        data = data or {}
        ent = key(data)
        if service == "publish" and ent is not None:
            payload = str(data["payload"])
            if payload.startswith("{"):
                payload = str(json.loads(payload)["command"]["displace"])
            hass.states.get(ent).state = payload
            continue
        st = hass.states.get(ent) if isinstance(ent, str) else None
        if st is None:
            continue
        if service == "select_option":
            st.state = str(data["option"])
        elif service in ("set_value", "set_temperature"):
            v = data.get("value", data.get("temperature"))
            st.state = str(int(v) if float(v).is_integer() else v)
        elif service in ("turn_on", "turn_off"):
            st.state = "on" if service == "turn_on" else "off"
    hass.services.calls.clear()
    return calls


def plan(space, dhw, displace, valve, setpoints, start=T0, dhw_reason=None):
    n = len(space)
    return OptimizationResult(
        power_schedule=list(space), room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[21.0] * n,
        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[1.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=list(setpoints), status="ok",
        dhw_power_schedule=list(dhw), displace_schedule=list(displace), valve_target_schedule=list(valve),
    )


def coord(hass, entry, freq=None):
    c = Coord(hass, entry)
    entry.runtime_data = c
    if freq is not None:
        c._freq_map.recommend = freq
    c._freq_last_write = None
    return c


async def cycle(c, at, post=False, cut=True, fresh=True):
    """The cycle's write half at instant ``at``: cut the action from the plan, then every writer."""
    dt_util.freeze(at)
    if fresh:
        c._last_optimization = at
    if cut:
        c._cut_action()
    await c._apply_action()
    await c.async_publish_current_action(reason="scheduled_update")
    await c._command_frequency()
    await c._command_valve_target()
    await c._async_drive_pumps()
    if post:
        c._legionella.disinfect.observe(InputReader(c.hass, dict(c.entry.data)))
        await c._legionella.async_track_cycle(None)
