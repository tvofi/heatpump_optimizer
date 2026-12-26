"""The reader on a meter that reports every second for ten days: peak memory, a day at a time against all at once; and what it says with no recorder."""
import asyncio, gc, sys, tracemalloc
from datetime import timedelta
from types import SimpleNamespace as NS
from heatpump_optimizer import const as C, setup_check as sc, setup_history as sh
class Hass:
    config, data, states = NS(components={"recorder"}), {}, NS(get=lambda entity_id: None)
    async def async_add_executor_job(self, f, *a): return f(*a)
days = []
async def history(hass, start, end, ids):
    days.append(end - start); n = int((end - start).total_seconds()); return {"sensor.power": [NS(state="2.0", entity_id="sensor.power", attributes={"unit_of_measurement": "kW", "device_class": "power"}, last_updated=start + timedelta(seconds=i)) for i in range(n)]}, 1
sh.async_history = history
sh.er = NS(async_get=lambda hass: NS(async_get_entity_id=lambda *a: None))  # the stand-in registry has no lookup
entry = NS(data={C.CONF_POWER_ENTITY: "sensor.power", C.CONF_HEATER_ON_POWER_METER: False}, options={}, entry_id="e")
tracemalloc.start(); e = asyncio.run(sh.async_evidence(Hass(), entry)); day = tracemalloc.get_traced_memory()[1]; print("reads", len(days), "of", days[0], "| grid", len(e.kw), "| verdict", [(v.rule, v.state) for v in sc.review(e)])
gc.collect(); tracemalloc.reset_peak()
async def whole(): return await history(None, sh.dt_util.utcnow() - sh.SPAN, sh.dt_util.utcnow(), [])
x = asyncio.run(whole()); print(f"peak: a day at a time {day / 1e6:.0f} MB, ten days at once {tracemalloc.get_traced_memory()[1] / 1e6:.0f} MB (bare stand-in states)")
Hass.config = NS(components=set()); e = asyncio.run(sh.async_evidence(Hass(), entry)); print("no recorder:", [(v.rule, v.state, v.why) for v in sc.review(e)])
