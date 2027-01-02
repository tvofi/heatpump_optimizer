"""Comfort, Boost or Auto chosen, Away on; Away ends (clock, by hand, presence) while no price covers now, or while every solve fails. q7.py <mode>"""
from common import *
async def one(chosen, how, solver):
    pres = dict(cfg={"away_enabled": True, "away_presence_entity": "input_boolean.away"}, states={"input_boolean.away": "off"}) if how == "presence" else {}
    fresh(); SOLVE["fail"] = False
    r = Rig(**{**K, "t_out": -15.0, **pres}); r.price = lambda t: 3.0 if t.hour < 22 else 0.2
    await r.start(); await r.cycle(30, 1); await r.call("set_mode", {"mode": chosen}); await r.settle(); await r.cycle(30)
    home = see(r)
    if how == "presence": r.extra["input_boolean.away"] = "on"; r.touch(); await r.settle()
    else: await r.call("set_away", {"active": True, **({"return_time": (r.now + 100 * M).isoformat()} if how == "clock" else {})}); await r.settle()
    await r.cycle(30, 2); away = see(r)
    if solver: SOLVE["fail"] = True
    else: no_prices(r)
    await r.cycle(30)
    if how == "hand": await r.call("set_away", {"active": False}); await r.settle()
    if how == "presence": r.extra["input_boolean.away"] = "off"; r.touch()
    trail = []
    for i in range(10):
        r.vals["sensor.indoor"] = (str(round(18.0 - i * 0.4, 1)), "°C")
        await r.cycle(30); s = see(r); trail.append("/".join(s["pump"].values()))
    say = [f"{30*(i+1)}:{t}" for i, t in enumerate(trail) if i == 0 or t != trail[i-1]]
    row(chosen, "| Away ends by", how, "|", "every solve fails" if solver else "no price covers now", "| home", "/".join(home["pump"].values()), "| away", "/".join(away["pump"].values()), away["force"], "| after the end, min:", " -> ".join(say), "| mode", s["force"], "stale", s["stale"], "away", s["away"], r.errors[:1])
async def main():
    for how in ("clock", "hand", "presence"):
        for solver in (False, True):
            try: await one(sys.argv[1], how, solver)
            except Exception:
                import traceback; traceback.print_exc()
asyncio.run(main())
