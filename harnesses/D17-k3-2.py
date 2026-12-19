"""V2 own harness for D17-k3-2.
Promise (strings.json services.apply_topology): layouts are accepted 'only when
this system's configuration can honor them -- a two-tank layout needs a
wood-tank probe'; field wood: 'switch the wood / external-heat tank on or off
for this system'.  Oracle from the doc's stated requirement (probe present),
not from topology_layout_valid.
Case A: install with a wood-tank probe configured, wood toggle off; user sends
  {layout: two_tank_4way, wood: true}. Doc: probe present, tank switched on -> accept.
Case B (card tank bar, reproduced literally): read setup_topology.layout from
  the plan sensor attribute as persistTanks does, send {layout, dhw, wood:false},
  reload, read again, send {layout, dhw, wood:true}, reload.  Metric: layout the
  running model uses and the published setup_topology.layout, before vs after.
Run from WT:  PYTHONPATH=tests/hastub python3 OUT/D17-k3-2.py
"""
import os, asyncio, sys
from datetime import timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integ
from heatpump_optimizer.sensor import SpaceHeatingPlanSensor
from homeassistant.helpers.storage import _reset_store_disk
from homeassistant.util import dt as dt_util

BASE = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.lower",
        "mixing_valve_mode": "manual", "wood_tank_top_entity": "sensor.wood_top",
        "wood_tank_bottom_entity": "sensor.wood_bot", "dhw_tank_volume": 180.0}

def mkhass():
    hass = FakeHass()
    hass.async_create_task = lambda coro, name=None, eager_start=True: coro.close()
    hass.bus.async_fire = lambda *a, **k: None
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
    for e, v in (("sensor.indoor", "21"), ("sensor.outdoor", "-3"), ("sensor.lower", "20.5"),
                 ("sensor.wood_top", "60"), ("sensor.wood_bot", "40")):
        hass.states.set(e, FakeState(v))
    return hass

def published(entry):
    c = entry.runtime_data
    s = SpaceHeatingPlanSensor(c, entry)
    st = (s.extra_state_attributes or {}).get("setup_topology") or {}
    return st.get("layout"), c._thermal_model.params.topology_layout, (st.get("wood") or {}).get("present")

async def main():
    # Case A
    _reset_store_disk(); hass = mkhass()
    entry = FakeEntry(data={**BASE, "wood_furnace_enabled": False}, entry_id="A")
    await ha_setup_entry(integ, hass, entry)
    try:
        await hass.services.async_call("heatpump_optimizer", "apply_topology", {"layout": "two_tank_4way", "wood": True})
        a_ok, err = 1, None
    except Exception as e:
        a_ok, err = 0, f"{type(e).__name__}: {e}"
    print(f"# caseA probe configured, wood off, call two_tank_4way+wood:true -> accepted={a_ok} err={err}")
    print(f"RESULT caseA_accepted={a_ok}")
    # Case B
    _reset_store_disk(); hass = mkhass()
    entry = FakeEntry(data={**BASE, "wood_furnace_enabled": True, "topology_layout": "two_tank_4way"}, entry_id="B")
    await ha_setup_entry(integ, hass, entry)
    start = published(entry)
    print(f"# caseB start published/model/wood_present={start}")
    for wood in (False, True):
        lay = published(entry)[0] or "single_tank_valve"
        try:
            await hass.services.async_call("heatpump_optimizer", "apply_topology", {"layout": lay, "dhw": True, "wood": wood})
            r = "ok"
        except Exception as e:
            r = f"{type(e).__name__}"
        await ha_unload_entry(integ, hass, entry); await ha_setup_entry(integ, hass, entry)
        print(f"# caseB sent layout={lay} wood={wood} -> {r}; now published/model/wood_present={published(entry)} stored={entry.options.get('topology_layout')}")
    end = published(entry)
    print(f"RESULT caseB_start_model_layout={start[1]}")
    print(f"RESULT caseB_end_model_layout={end[1]}")
    print(f"RESULT caseB_layout_lost={int(end[1] != start[1])}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")

asyncio.run(main())
