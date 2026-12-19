"""V2 own harness for D17-k3-6.
Promise: README.md:770-771 buttons 'Arm the commissioning step test for the next
mild, cheap night' / 'Arm the power-response sweep for the next mild, cheap
night'; docs/how-it-works.md:1282 'while the fit waits for its 30-day gap'.
Own drive: a full Home Assistant restart rather than a reload -- a NEW hass
object over the same persisted store disk (the finder reused one hass), entry
rebuilt from the same data/options.  Own metric read off the published surface:
data['system_identification'] phase/kind/last_run and the Learning Model Status
sensor's system_identification_outcome attribute, before vs after; and whether a
second press after a recorded fit end (production _finish) is refused before
and after the restart (the 30-day gap).
Run from WT:  PYTHONPATH=tests/hastub python3 OUT/D17-k3-6.py
"""
import os, sys, asyncio, tempfile, logging
from datetime import timedelta
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "custom_components", "tests/hastub")]
logging.disable(logging.WARNING)
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integ
from heatpump_optimizer import const, button
from heatpump_optimizer.sensor import ModelStatusSensor
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage as _storage

FULL = {const.CONF_SYSID_ENABLED: True, const.CONF_PUMP_DUTY_MODE: "control",
        const.CONF_SPACE_SETPOINT_UNIT: "flow", const.CONF_SPACE_SETPOINT_ENTITY: "number.flow",
        const.CONF_POWER_ENTITY: "sensor.p"}

class RunHass(FakeHass):
    def async_create_task(self, coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); self._tasks.append(t); return t

async def settle(hass):
    for _ in range(20):
        p = [t for t in hass._tasks if not t.done()]
        if not p: return
        await asyncio.gather(*p, return_exceptions=True)

def mkhass():
    hass = RunHass(); hass.bus.async_fire = lambda *a, **k: None
    hass.states.set("sensor.indoor", FakeState("21.0")); hass.states.set("sensor.outdoor", FakeState("2.0"))
    hass.states.set("sensor.p", FakeState("1.0", attributes={"unit_of_measurement": "kW"}))
    hass.states.set("number.flow", FakeState("33", attributes={"min": 20, "max": 55}))
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.3 + 0.05 * (h % 6)} for h in range(48)]}))
    return hass

def mkentry(extra, eid):
    return FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
                           "price_source": "entity", "price_entity": "sensor.prices", **extra}, entry_id=eid)

async def buttons(hass, entry):
    out = []
    def add(es):
        for e in es: e.hass = hass
        out.extend(es)
    await button.async_setup_entry(hass, entry, add)
    return {b._key: b for b in out}

async def press(b):
    try:
        await b.async_press(); return None
    except Exception as e:
        return getattr(e, "translation_key", type(e).__name__)

def view(entry):
    c = entry.runtime_data
    si = (c.data or {}).get("system_identification") or {}
    out = (ModelStatusSensor(c, entry).extra_state_attributes or {}).get("system_identification_outcome")
    return si.get("phase"), si.get("kind"), si.get("last_run"), out

async def restart(hass, entry, extra, eid):
    await ha_unload_entry(integ, hass, entry); await settle(hass)
    h2 = mkhass()  # a new Home Assistant process; the store disk is kept
    e2 = mkentry(extra, eid)
    await ha_setup_entry(integ, h2, e2); await settle(h2)
    await e2.runtime_data.async_refresh()
    return h2, e2

async def armed_case(key, extra, eid):
    _storage._DISK.clear(); _storage._VERSIONS.clear()
    hass = mkhass(); entry = mkentry(extra, eid)
    await ha_setup_entry(integ, hass, entry); await settle(hass)
    bs = await buttons(hass, entry)
    r = await press(bs[key]); await entry.runtime_data.async_refresh()
    before = view(entry)
    h2, e2 = await restart(hass, entry, extra, eid)
    after = view(e2)
    print(f"# {key}: press={r} before={before[:3]} outcome_before={str(before[3])[:80]!r}")
    print(f"# {key}: after={after[:3]} outcome_after={str(after[3])[:80]!r}")
    await ha_unload_entry(integ, h2, e2); await settle(h2)
    return int(before[0] == "armed"), int(after[0] == "armed")

async def gap_case():
    extra = {const.CONF_SYSID_ENABLED: True}
    _storage._DISK.clear(); _storage._VERSIONS.clear()
    hass = mkhass(); entry = mkentry(extra, "gap")
    await ha_setup_entry(integ, hass, entry); await settle(hass)
    bs = await buttons(hass, entry)
    assert await press(bs["system_identification"]) is None
    c = entry.runtime_data
    try:
        c._sysid._finish(dt_util.now())
    except Exception:
        pass
    await c.async_refresh()
    lr_before = view(entry)[2]
    ref_before = await press(bs["system_identification"])
    h2, e2 = await restart(hass, entry, extra, "gap")
    lr_after = view(e2)[2]
    bs2 = await buttons(h2, e2)
    ref_after = await press(bs2["system_identification"])
    print(f"# gap: last_run before={lr_before} after={lr_after}; second press before={ref_before!r} after={ref_after!r}")
    await ha_unload_entry(integ, h2, e2); await settle(h2)
    return int(ref_before is not None), int(ref_after is not None)

async def main():
    fb, fa = await armed_case("system_identification", FULL, "fit")
    sb, sa = await armed_case("power_response_sweep", FULL, "sweep")
    gb, ga = await gap_case()
    print(f"RESULT fit_press_armed_before_restart={fb} armed_after_restart={fa}")
    print(f"RESULT sweep_press_armed_before_restart={sb} armed_after_restart={sa}")
    print(f"RESULT fit_gap_refuses_before_restart={gb} after_restart={ga}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
asyncio.run(main())
