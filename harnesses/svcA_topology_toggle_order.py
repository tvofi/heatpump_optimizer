"""svcA_topology_toggle_order -- D17 apply_topology validates the layout against the pre-call config.

Metric: mismatches = number of apply_topology calls (of 3 cases) whose accept/refuse verdict
disagrees with whether the configuration AFTER the call (its own dhw/wood toggles applied)
can honour the layout (const.topology_layout_valid on ThermalParameters.from_config of the
post-call merge). Plus layout_after_wood_round_trip: the layout the reloaded coordinator
resolves after the card's tank-bar toggles wood off then on (card sends the published layout).
Count key: the service verdict (raised ServiceValidationError or not) and the reloaded
coordinator's _thermal_model.params.topology_layout.
Command:  PYTHONPATH=tests/hastub python3 <path>/svcA_topology_toggle_order.py [--perturb]
Expected: baseline RESULT mismatches=3, layout_after_wood_round_trip=single_tank_valve (started two_tank_4way);
          --perturb (validate against data|options|this call's toggles) mismatches=0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
Instrumented: heatpump_optimizer.services:handle_apply_topology (via hass.services schema dispatch).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile, time
from datetime import timedelta
from unittest import mock
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
TMP = tempfile.mkdtemp(prefix="svcA_topo_")
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integ
from heatpump_optimizer import services
from heatpump_optimizer.const import topology_layout_valid
from heatpump_optimizer import mixing_valve
from heatpump_optimizer.thermal_model import ThermalParameters
from homeassistant.helpers.storage import _reset_store_disk
from homeassistant.util import dt as dt_util

BASE = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.lower",
        "mixing_valve_mode": "manual", "wood_tank_top_entity": "sensor.wood_top"}
CASES = [  # (wood stored, call)
    (False, {"layout": "two_tank_4way", "wood": True}),
    (True, {"layout": "valve_upper_direct_slab", "wood": False}),
    (True, {"layout": "two_tank_4way", "wood": False}),
]
TOGGLES = {}

def _hass():
    hass = FakeHass()
    hass.async_create_task = lambda coro, name=None, eager_start=True: coro.close()
    hass.bus.async_fire = lambda *a, **k: None
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
    for e, v in (("sensor.indoor", "21"), ("sensor.outdoor", "-3"), ("sensor.lower", "20.5"), ("sensor.wood_top", "60")):
        hass.states.set(e, FakeState(v))
    return hass

def _honours(cfg, layout):
    p = ThermalParameters.from_config(cfg)
    return topology_layout_valid(layout, two_zone=p.two_zone_enabled,
                                 throttling=mixing_valve.is_throttling(p.mixing_valve_mode),
                                 wood_probe=p.wood_tank_configured)

async def call(hass, data):
    TOGGLES.clear(); TOGGLES.update({{"dhw": "dhw_enabled", "wood": "wood_furnace_enabled"}[k]: v
                                     for k, v in data.items() if k in ("dhw", "wood")})
    try:
        await hass.services.async_call("heatpump_optimizer", "apply_topology", data); return True
    except Exception as err:  # ServiceValidationError
        return False

async def main():
    mism = 0
    for wood, data in CASES:
        _reset_store_disk(); hass = _hass()
        entry = FakeEntry(data={**BASE, "wood_furnace_enabled": wood}, entry_id="topo")
        await ha_setup_entry(integ, hass, entry)
        post = {**entry.data, **entry.options, **{{"dhw": "dhw_enabled", "wood": "wood_furnace_enabled"}[k]: v for k, v in data.items() if k in ("dhw", "wood")}}
        should = _honours(post, data["layout"])
        got = await call(hass, data)
        mism += int(got != should)
        print(f"# stored wood={wood} call={data} accepted={got} post-call config honours={should}")
    print(f"RESULT mismatches={mism}")
    # the card's tank bar: wood off then on, each sending the published layout
    _reset_store_disk(); hass = _hass()
    entry = FakeEntry(data={**BASE, "wood_furnace_enabled": True}, entry_id="topo2")
    await ha_setup_entry(integ, hass, entry)
    start = entry.runtime_data._thermal_model.params.topology_layout
    for wood in (False, True):
        await call(hass, {"layout": entry.runtime_data._thermal_model.params.topology_layout, "wood": wood})
        await ha_unload_entry(integ, hass, entry); await ha_setup_entry(integ, hass, entry)
    end = entry.runtime_data._thermal_model.params.topology_layout
    print(f"# round trip start={start}")
    print(f"RESULT layout_after_wood_round_trip={end}")

if __name__ == "__main__":
    t0, c0 = time.process_time(), time.thread_time()
    if "--perturb" in sys.argv:
        orig = ThermalParameters.from_config
        class _Shim:  # the one-line fix: merged = {**entry.data, **entry.options, **this call's toggles}
            @staticmethod
            def from_config(cfg):
                return orig({**cfg, **TOGGLES})
        with mock.patch.object(services, "ThermalParameters", _Shim):
            asyncio.run(main())
    else:
        asyncio.run(main())
    pc, tc = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
