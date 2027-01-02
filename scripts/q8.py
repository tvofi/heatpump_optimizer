"""The control: Comfort chosen by hand while no price covers now and the plan had the pump off. Nothing else pressed."""
from common import *
async def main():
    for m in ("comfort", "boost"):
        fresh(); r = Rig(**{**K, "t_out": -15.0}); r.price = lambda t: 3.0 if t.hour < 22 else 0.2; r.vals["sensor.indoor"] = ("23.5", "°C")
        await r.start(); await r.cycle(30, 2); a = "/".join(see(r)["pump"].values()); no_prices(r); await r.call("set_mode", {"mode": m}); await r.settle()
        t = []
        for _ in range(8): await r.cycle(30); t.append("/".join(see(r)["pump"].values()))
        row(m, "chosen in an outage | before", a, "| after 30 min", t[0], "| 240 min", t[-1])
asyncio.run(main())
