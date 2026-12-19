"""Lens-2 harness for D17-k3-7 (independent of the finder's).

Doc promise: README.md:836-837 "setting it [the climate target] records a comfort-weight observation".
Metric: after N thermostat target changes with comfort learning on, (a) the override count the
LIVE coordinator's learner holds, and (b) the override count persisted in the accuracy store
(the 'comfort' document), read after a final unload (so anything an unload saves is counted).
The update listener is not called by hand: FakeEntry.add_update_listener is made to keep the
listener, and async_update_entry schedules it with hass.async_create_task, exactly as Home
Assistant's ConfigEntries.async_update_entry does; config_entries.async_reload = unload + setup.
The climate entity is driven through its own async_set_temperature (what climate.set_temperature
calls). Arms: learning on (N=6), learning off (null), and a no-reload arm where the listener is
not registered (the record itself works).
Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k3-7.py
"""
import os, sys, asyncio, tempfile, logging, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
from datetime import timedelta
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "custom_components", "tests/hastub")]
os.environ.setdefault("TMPDIR", tempfile.mkdtemp())
logging.disable(logging.WARNING)
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import const, climate
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage as _storage

N_SET = [22.0, 20.0, 22.5, 20.0, 22.5, 20.5]


class H(FakeHass):
    def async_create_task(self, coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro)
        self._tasks.append(t)
        return t


async def drain(hass):
    for _ in range(50):
        await asyncio.sleep(0)
        p = [t for t in hass._tasks if not t.done()]
        if not p:
            return
        await asyncio.gather(*p, return_exceptions=True)


def persisted_overrides():
    for k, v in _storage._DISK.items():
        try:
            d = json.loads(v) if isinstance(v, str) else v
        except Exception:
            continue
        blob = d.get("data", d) if isinstance(d, dict) else None
        if isinstance(blob, dict) and "comfort" in blob and isinstance(blob["comfort"], dict):
            c = blob["comfort"]
            ev = c.get("overrides") or c.get("events") or []
            return len(ev) if isinstance(ev, list) else ev, sorted(c.keys())
    return None, None


async def arm(learning, listen):
    _storage._DISK.clear(); _storage._VERSIONS.clear()
    hass = H()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("0.0"))
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.6", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.4 + 0.15 * ((h * 7) % 5), 3)} for h in range(48)]}))
    entry = FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
                            "price_source": "entity", "price_entity": "sensor.prices", const.CONF_DHW_TANK_VOLUME: 200.0,
                            const.CONF_COMFORT_LEARNING_ENABLED: learning})
    listeners = []

    def add_listener(fn):
        if listen:
            listeners.append(fn)
        def remove():
            if fn in listeners:
                listeners.remove(fn)
        return remove
    entry.add_update_listener = add_listener
    ce = hass.config_entries
    orig_update = ce.async_update_entry

    def update_entry(e, options=None, **kw):  # HA: apply, then schedule each update listener as a task
        before = dict(e.options)
        orig_update(e, options=options, **kw)
        if dict(e.options) != before:
            for fn in list(listeners):
                hass.async_create_task(fn(hass, e))
        return True
    ce.async_update_entry = update_entry
    reloads = [0]

    async def reload(_id):
        reloads[0] += 1
        await ha_unload_entry(integration, hass, entry)
        await ha_setup_entry(integration, hass, entry)
    ce.async_reload = reload
    await ha_setup_entry(integration, hass, entry)
    await drain(hass)
    await entry.runtime_data.async_refresh()
    await drain(hass)
    for t in N_SET:
        ents = []
        await climate.async_setup_entry(hass, entry, lambda es: [setattr(x, "hass", hass) or ents.append(x) for x in es])
        ent = [x for x in ents if isinstance(x, climate.HeatPumpOptimizerClimate)][0]
        await ent.async_set_temperature(temperature=t)
        await drain(hass)
        await entry.runtime_data.async_refresh()
        await drain(hass)
    live = entry.runtime_data._comfort_learner.overrides
    live_n = len(live) if isinstance(live, (list, tuple)) else live
    await ha_unload_entry(integration, hass, entry)
    await drain(hass)
    stored, keys = persisted_overrides()
    return live_n, stored, reloads[0], keys


async def main():
    on = await arm(True, True)
    off = await arm(False, True)
    nr = await arm(True, False)
    print(f"# on: live={on[0]} stored={on[1]} reloads={on[2]} comfort_keys={on[3]}")
    print(f"# off: live={off[0]} stored={off[1]} reloads={off[2]}")
    print(f"# no-listener: live={nr[0]} stored={nr[1]} reloads={nr[2]}")
    print(f"RESULT sets={len(N_SET)}")
    print(f"RESULT live_overrides_learning_on={on[0]}")
    print(f"RESULT stored_overrides_learning_on={on[1]}")
    print(f"RESULT reloads_learning_on={on[2]}")
    print(f"RESULT null_learning_off_live={off[0]}")
    print(f"RESULT null_no_reload_live={nr[0]}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")

asyncio.run(main())
