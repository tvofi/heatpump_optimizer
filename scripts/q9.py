"""One step of a chain of releases on one disk, the pump's own entities carried along. q9.py IN|- OUT CASE first|next"""
from common import *
inp, outp, case, part = sys.argv[1:5]
ASK = {"auto": ("auto", []), "auto, boost 4 h": ("auto", [("set_boost", {"channel": "space", "duration": 240})]), "auto, block 4 h": ("auto", [("set_boost", {"channel": "all", "block": True, "duration": 240})]),
       "auto, away": ("auto", [("set_away", {"active": True})]), "off, away": ("off", [("set_away", {"active": True})]), "comfort": ("comfort", []), "auto, away 9 h": ("auto", [("set_away", {"active": True, "return_time": 9})])}
async def main():
    d = json.load(open(inp)) if part == "next" else None
    fresh()
    if d: storage._DISK.update(d["disk"])
    r = Rig(t0=datetime.fromisoformat(d["now"]) + 5 * M if d else T0, **{**K, "t_out": -10.0})
    if d:
        for k, v in d["pump"].items(): r.act[k] = (v, r.act[k][1])
    await r.start(); await r.cycle(30)
    if not d:
        mode, calls = ASK[case]
        for s, x in calls:
            x = dict(x)
            if "return_time" in x: x["return_time"] = (r.now + x["return_time"] * H).isoformat()
            await r.call(s, x); await r.settle()
        if mode != "auto": await r.call("set_mode", {"mode": mode}); await r.settle()
    await r.cycle(30); await r.drain(); s = see(r); h = boost.held_for(r.c)
    res = [s["chosen"], s["a"], s["kw"], s["away"], "/".join(s["pump"].values()), s["holds"], h.active("space", r.now), h.block_active("space", r.now), json.loads(next(v for k, v in storage._DISK.items() if k.endswith("_off_restore"))) if any(k.endswith("_off_restore") for k in storage._DISK) else None, r.errors[:1]]
    json.dump({"disk": dict(storage._DISK), "now": r.now.isoformat(), "pump": {k: v[0] for k, v in r.act.items()}, "res": res}, open(outp, "w"))
asyncio.run(main())
