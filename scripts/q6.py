"""v12.0.0's disk read here, this disk read by v12.0.0, and forward again; with a long Away, a pause, a room's wish and a running boost.
q6.py write OUT | touch IN OUT MIN [boost] | read IN MIN   (touch runs on v12.0.0)"""
from common import *
what, a = sys.argv[1], sys.argv[2:]
def docs(): return {k.rsplit("_", 1)[1]: json.loads(v) for k, v in storage._DISK.items() if k.endswith(("_boost", "_away"))}
def strip(d): return json.dumps({k: v.get("data", v) for k, v in d.items()})
async def write():
    r = await up()
    await r.call("set_away", {"active": True, "return_time": (r.now + 100 * H).isoformat()}); await r.settle()
    await r.call("set_boost", {"channel": "dhw", "duration": 240}); await r.drain()
    await ask(r, w.Wish("pause", "house", None, r.now + 5 * H)); await ask(r, w.Wish("room", "zone:x", None, r.now + 50 * H, 22.0))
    row("written", strip(docs())); json.dump({"disk": dict(storage._DISK), "now": r.now.isoformat()}, open(a[0], "w"))
async def start(src, mins):
    d = json.load(open(src)); fresh(); storage._DISK.update(d["disk"])
    r = Rig(t0=datetime.fromisoformat(d["now"]) + mins * M, **K); await r.start(); await r.cycle(30); return r
async def touch():
    r = await start(a[0], int(a[2]))
    h = boost.held_for(r.c)
    if len(a) > 3: await r.call("set_boost", {"channel": "space", "duration": 60}); await r.drain()
    row("v12 reads: away", r.c.data.get("away_active"), "boost dhw", h.active("dhw", r.now), "mode", r.c.mode, "err", r.errors[:1]); row("v12 leaves", strip(docs()))
    json.dump({"disk": dict(storage._DISK), "now": r.now.isoformat()}, open(a[1], "w"))
async def read():
    r = await start(a[0], int(a[1])); b = w.book_of(r.c)
    row("here again:", r.now.isoformat()[:16], [(k, x.until and x.until.isoformat()[:16]) for k, x in b.held.items()], see(r)["force"], "away", r.c.data.get("away_active"), r.errors[:1])
go({"write": write, "touch": touch, "read": read}[what]) if False else asyncio.run({"write": write, "touch": touch, "read": read}[what]())
