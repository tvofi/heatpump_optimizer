"""Shared helpers of the nzone-publish probes: a real coordinator over the test stubs, its zones made by the options form's own code."""
import asyncio, json, sys, os
from datetime import datetime, timedelta, timezone
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from harness import FakeEntry, FakeHass, FakeState
import solve_state  # noqa: F401
import heatpump_optimizer as integ
from heatpump_optimizer import zone_answers as za, zone_groups as zg, sensor as sn, rooms, const as C
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.thermal_model import ThermalParameters

BASE = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
        "target_temperature": 21.0, "min_temperature": 19.0, "dhw_enabled": False}

def made(answers, data):
    """``answers`` as the options form stores them."""
    return za.build_groups(answers, data, ThermalParameters.from_config(data))

def house(answers=(), rooms_said=None, indoor=21.25, extra=None, states=None, stored=None):
    rooms_said = rooms_said or {}
    now = datetime.now(timezone.utc)
    st = {e: (v if isinstance(v, FakeState) else FakeState(str(v), last_updated=now - timedelta(minutes=5))) for e, v in rooms_said.items()}
    if indoor is not None:
        st["sensor.indoor"] = FakeState(str(indoor), last_updated=now - timedelta(minutes=3))
    st["sensor.outdoor"] = FakeState("-2.0", last_updated=now - timedelta(minutes=3))
    st.update(states or {})
    data = {**BASE, "outdoor_temp_entity": "sensor.outdoor", "room_temperature_entities": list(rooms_said), **(extra or {})}
    if indoor is None:
        data.pop("indoor_temp_entity")
    if stored is not None:
        data["zone_groups"] = stored
    elif answers:
        data["zone_groups"] = made(answers, data)
    hass, entry = FakeHass(st), FakeEntry(data=data)
    coord = Coord(hass, entry)
    async def _fetched():
        return 0
    start = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=2)
    coord._fetch_tibber_prices = _fetched
    coord._prices = [{"starts_at": (start + timedelta(hours=h)).isoformat(), "total": 1.0 + h % 5 / 5, "price": 1.0} for h in range(50)]
    return coord, entry

def cycle(coord):
    asyncio.run(coord._async_update_data())
    coord.data = coord._build_data_dict()
    return coord.data

def light(coord):
    """A cycle's reads and the payload, no solve."""
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return coord.data

def attrs(coord, entry):
    return sn.SpaceHeatingPlanSensor(coord, entry).extra_state_attributes

def show(rows, *keys):
    keys = keys or ("group_id", "label", "temperature", "measured", "age_minutes", "heated", "target_c", "min_c", "verdict", "call_share")
    for r in rows or []:
        print("   ", {k: r.get(k) for k in keys})
