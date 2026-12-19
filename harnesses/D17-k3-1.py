"""V2 own harness for D17-k3-1 (independent of finder).
Promise (strings.json services.apply_manual_plan; README.md:923-928): an empty
space_slots list forces space heating off until expiry; only safety (tank min,
legionella, comfort floor) releases a pinned-off slot, and any released slot is
reported in the plan sensors' manual_override attribute.
Drive: apply_manual_plan FIRST (in auto), THEN set_mode (user switches mode
while the pin holds) -- the reverse order from the finder.  Outdoor mild (+8),
indoor 22.5 (above the 21 default comfort; no comfort-floor safety reason).
Metric per mode, over 3 cycles: cycles where the heat-pump switch entity was
written ON (or left on) by the integration AND the SpaceHeatingPlanSensor's
manual_override attribute is non-null with zero released space steps.
Run from WT:  PYTHONPATH=tests/hastub python3 OUT/D17-k3-1.py
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile
from datetime import timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2k31_"))
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry
import heatpump_optimizer as integ
from heatpump_optimizer.sensor import SpaceHeatingPlanSensor
from homeassistant.helpers.storage import _reset_store_disk
from homeassistant.util import dt as dt_util

def mkhass():
    hass = FakeHass(); hass._t = []
    def ct(coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); hass._t.append(t); return t
    hass.async_create_task = ct
    hass.bus.async_fire = lambda *a, **k: None
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("1.0", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 1.0 + 0.2 * (h % 6)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("22.5"))
    hass.states.set("sensor.outdoor", FakeState("8.0"))
    hass.states.set("switch.hp", FakeState("on"))
    return hass

async def drain(hass):
    for _ in range(5):
        p = [t for t in hass._t if not t.done()]
        if not p: return
        await asyncio.wait(p, timeout=30)

async def run(mode):
    _reset_store_disk()
    hass = mkhass()
    entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices",
                            "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
                            "outdoor_temp_entity": "sensor.outdoor", "heat_pump_switch_entity": "switch.hp"},
                      entry_id="v2k31")
    await ha_setup_entry(integ, hass, entry); await drain(hass)
    c = entry.runtime_data
    await c.async_refresh()
    await hass.services.async_call("heatpump_optimizer", "apply_manual_plan", {"space_slots": []})
    if mode != "auto":
        await hass.services.async_call("heatpump_optimizer", "set_mode", {"mode": mode})
    sensor = SpaceHeatingPlanSensor(c, entry)
    hits = 0
    for cyc in range(3):
        n0 = len(hass.services.calls)
        await c.async_refresh(); await drain(hass)
        writes = [(d, s) for d, s, data in hass.services.calls[n0:]
                  if d in ("switch", "homeassistant") and "switch.hp" in str(data)]
        if writes and writes[-1][1] in ("turn_on", "turn_off"):
            hass.states.set("switch.hp", FakeState("on" if writes[-1][1] == "turn_on" else "off"))
        on = hass.states.get("switch.hp").state == "on"
        attrs = sensor.extra_state_attributes
        mo = attrs.get("manual_override")
        rel = len((mo or {}).get("released_space", []) or [])
        act = c.data.get("current_action") or {}
        hit = int(on and bool(act.get("heat_pump_on")) and mo is not None and rel == 0)
        hits += hit
        print(f"# mode={mode} cyc={cyc} writes={writes[-2:]} switch={hass.states.get('switch.hp').state} "
              f"action_on={act.get('heat_pump_on')} power={act.get('power')} sensor_state={sensor.native_value} "
              f"manual_override={'set' if mo else None} released_space={rel}")
    return hits

for mode in ("auto", "comfort", "boost"):
    print(f"RESULT pin_off_run_while_reported_{mode}={asyncio.run(run(mode))}/3")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
