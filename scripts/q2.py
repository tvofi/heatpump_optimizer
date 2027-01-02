"""Two people at once, and kinds that contradict each other: really interleaved presses, saves that yield."""
from common import *
from heatpump_optimizer import away as am
import heatpump_optimizer.store as st
async def slow_saves():
    real = storage.Store.async_save
    async def save(self, data):
        await asyncio.sleep(0); await asyncio.sleep(0.002); return await real(self, data)
    storage.Store.async_save = save
def disk():
    out = {}
    for k, v in storage._DISK.items():
        if k.endswith(("_boost", "_away")): out[k.rsplit("_", 1)[1]] = json.loads(v)
    return out
def agree(r):
    """the record held and the one a restart would read"""
    b = w.book_of(r.c); held = {(k, x.until and x.until.isoformat()) for k, x in b.held.items()}
    doc = disk().get("boost", {}); doc = doc.get("data", doc); h2 = boost.BoostState(); boost._adopt_stored(h2, doc, r.now)
    return held == {(k, x.until and x.until.isoformat()) for k, x in h2.book.held.items()}
async def both(name, *fs):
    for order in (fs, fs[::-1]):
        r = await up()
        res = await asyncio.gather(*(f(r) for f in order), return_exceptions=True)
        await r.settle()
        s = see(r)
        row(name, "| book", sorted((k[0], k[1], x.until and x.until.isoformat()[11:16]) for k, x in w.book_of(r.c).held.items()), "| disk agrees", agree(r), "|", s["chosen"], s["force"], s["a"], s["kw"], s["dhw"], "away", s["away"], "told", boost.held_for(r.c).mode_told, [repr(x)[:90] for x in res if isinstance(x, Exception)], r.errors[:1])
def svc(name, **d):
    async def f(r):
        x = dict(d)
        if "ret" in x: x["return_time"] = (r.now + x.pop("ret") * H).isoformat()
        await r.call(name, x)
    return f
def kind(k, t, h, v=None):
    async def f(r): await ask(r, w.Wish(k, t, None, None if h is None else r.now + h * H, v))
    return f
async def same():
    await both("two boosts of the rooms, 30 and 120 min", svc("set_boost", channel="space", duration=30), svc("set_boost", channel="space", duration=120))
    await both("two Aways, 3 h and none", svc("set_away", active=True, ret=3), svc("set_away", active=True))
    await both("two Aways, 3 h and 6 h", svc("set_away", active=True, ret=3), svc("set_away", active=True, ret=6))
    await both("Away on and Away off", svc("set_away", active=True, ret=3), svc("set_away", active=False))
    await both("two pauses, 1 h and 3 h", kind("pause", "house", 1), kind("pause", "house", 3))
    await both("house 23 and a room 20", kind("room", "house", 2, 23.0), kind("room", "zone:lower", 3, 20.0))
async def cross():
    await both("boost against block of the rooms", svc("set_boost", channel="space", duration=60), svc("set_boost", channel="space", block=True))
    await both("pause against boost", kind("pause", "house", 2), svc("set_boost", channel="space", duration=60))
    await both("pause against Away", kind("pause", "house", 2), svc("set_away", active=True, ret=3))
    await both("pause against Comfort chosen", kind("pause", "house", 2), svc("set_mode", mode="comfort"))
    await both("pause against Off chosen", kind("pause", "house", 2), svc("set_mode", mode="off"))
    await both("Away against Boost chosen", svc("set_away", active=True), svc("set_mode", mode="boost"))
    await both("Away against a boost of hot water", svc("set_away", active=True), svc("set_boost", channel="dhw", duration=60))
    await both("hot water by 6 h against a block of it", kind("hot_water_by", "dhw", 6, 52.0), svc("set_boost", channel="dhw", block=True))
async def main_slow(f):
    await slow_saves(); await f()
async def s1(): await main_slow(same)
async def s2(): await main_slow(cross)
go(s1, s2)
