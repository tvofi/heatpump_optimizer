"""Frost hold on, the plan idle as the outage starts, the room falling: what the pump is told. q10.py prices|solver"""
from common import *
async def ticks(r):
    from heatpump_optimizer import pump_arbiter as pa
    for _ in range(2):
        for _ in range(3):
            r.now += 5 * M; r.touch(); held = pa.state_for(r.c)
            if held.wiring is not None: await pa.supply_tick(held, held.wiring)
            await pa.apply(r.c); await r.drain()
    await r.c.async_refresh(); await r.drain()
async def main():
    for hold in (True, False):
        fresh(); SOLVE["fail"] = False
        r = Rig(**{**K, "t_out": -15.0, "cfg": {"frost_hold": hold}}); r.price = lambda t: 3.0 if t.hour < 22 else 0.2; r.vals["sensor.indoor"] = ("23.5", "°C")
        await r.start(); await r.cycle(30, 2)
        if sys.argv[1] == "solver": SOLVE["fail"] = True
        else: no_prices(r)
        t = [f"0:{'/'.join(see(r)['pump'].values())}"]
        from heatpump_optimizer import pump_arbiter as pa
        for i in range(14):
            r.vals["sensor.indoor"] = (str(round(23.5 - 0.7 * (i + 1), 1)), "°C"); await ticks(r); x = "/".join(see(r)["pump"].values())
            if x != t[-1].split(":", 1)[1]: t.append(f"{30*(i+1)}:{x}")
        row("frost hold", hold, "|", sys.argv[1], "|", " -> ".join(t), "| room at the end", r.vals["sensor.indoor"][0], "| stale", r.c._plan_is_stale(), "holding", pa.state_for(r.c).frost_holding)
asyncio.run(main())
