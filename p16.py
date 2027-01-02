"""p16.py. Two wishes on one zone: a block, a boost ten minutes later, a block again; then a block pressed in the minute a boost ends. Prints one row per cycle; the two trees' outputs are compared."""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
M = timedelta(minutes=1)


def find(r, *words):
    got = [k for k in r.ents if k.startswith("switch.") and all(w in k for w in words)]
    if not got:
        print("RESULT no switch", words, sorted(k for k in r.ents if k.startswith("switch.")), flush=True)
    return r.ents[got[0]]


def row(r, tag):
    a = r.c.data.get("current_action") or {}
    h = sys.modules[type(r.c).__module__.rsplit('.', 1)[0] + '.boost'].held_for(r.c)
    on = [n for n in ("boost space", "block space", "boost dhw", "block dhw") if find(r, *n.split()).is_on]
    print("RESULT", json.dumps([tag, r.now.strftime("%H:%M"), on, a.get("action"), a.get("heat_pump_on"), round(a.get("space_power", a.get("power_kw", 0)) or 0, 2), str(h.space_settle_until), str(h.space_boosted), r.errors[:1]], default=str), flush=True)


async def step(r, minutes):
    r.now += minutes * M; r.touch(); await r.c.async_refresh(); await r.drain()


async def press(r, *words):
    await find(r, *words).async_turn_on(); await r.drain()


async def main():
    storage._DISK.clear()
    r = Rig(); await r.start(); await step(r, 30)
    for tag, words in (("block", ("block", "space")), ("boost on it", ("boost", "space")), ("block on that", ("block", "space"))):
        await press(r, *words); row(r, tag); await step(r, 10); row(r, "  ten minutes on")
    for _ in range(9):
        await step(r, 15); row(r, "  on")
    storage._DISK.clear()
    r = Rig(); await r.start(); await step(r, 30)
    await press(r, "boost", "space"); row(r, "second: boost")
    await step(r, 60); row(r, "  on")
    await step(r, 59); row(r, "  a minute before its end")
    r.now += 1 * M; r.touch()
    await press(r, "block", "space"); row(r, "block in the minute it ends")
    await step(r, 15); row(r, "  on")
    await step(r, 105); row(r, "  the block's end"); await step(r, 15); row(r, "  after")
asyncio.run(main())
