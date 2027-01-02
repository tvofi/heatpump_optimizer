"""Three orders in which two overlapping reads of a store land: is a save's wait over before both have?"""
import sys, os, asyncio
R = os.environ["HPO_TREE"]; sys.path[:0] = [R + "/tests", R + "/tests/hastub", R + "/custom_components"]
from homeassistant.helpers import storage
from heatpump_optimizer import store
from harness import FakeHass
async def order(first):
    s = store.QuarantiningStore(FakeHass(), 1, f"q6{first}"); g = [asyncio.Event(), asyncio.Event()]; it = iter(g); o = storage.Store.async_load
    async def parked(self): await next(it).wait()
    storage.Store.async_load = parked
    r = [asyncio.ensure_future(s.async_load()) for _ in g]; await asyncio.sleep(0.01)
    w = asyncio.ensure_future(s.async_wait_for_read()); await asyncio.sleep(0.01)
    g[first].set(); await asyncio.sleep(0.01); early = w.done(); g[1 - first].set(); await asyncio.wait({w, *r}, timeout=2); storage.Store.async_load = o
    return early
print("RESULT early: oldest lands first", asyncio.run(order(0)), "| newest first", asyncio.run(order(1)))
