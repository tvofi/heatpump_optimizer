"""A pause against Off by hand: over a restart inside and past it, in a house with and without a room sensor, in frost; what the switch and mode are."""
from common import *
import copy
async def one(name, **k):
    got = {}
    for how in ("off", "pause"):
        r = await up(**k)
        if how == "off": await r.call("set_mode", {"mode": "off"}); await r.settle()
        else: await ask(r, w.Wish("pause", "house", None, r.now + 3 * H))
        a = see(r); w1 = W(r); await r.cycle(30); await r.restart(10); await r.cycle(20); b = see(r); w2 = W(r)
        await r.reload(); await r.cycle(20); c = see(r); w3 = W(r)
        for s in (a, b, c): s.pop("chosen"); s.pop("stale")
        got[how] = (a, b, c, len(w1), w2, w3)
        if how == "pause":
            await r.cycle(30, 4); d = see(r)
            # a second pause that ends while down, in an outage of prices at the start
    row(name, "| pause equals Off pressed, restarted, reloaded:", [x == y for x, y in zip(got["off"], got["pause"])])
    if got["off"] != got["pause"]: row("   off  ", got["off"]); row("   pause", got["pause"])
    row("   after its end:", d)
async def sensor(): await one("room sensor, -15", t_out=-15.0)
async def nosensor(): await one("no room sensor, -15", t_out=-15.0, drop=("heat_pump_power_entity", "indoor_temp_entity"))
async def hold(): await one("no room sensor, frost hold", t_out=-15.0, cfg={"frost_hold": True}, drop=("heat_pump_power_entity", "indoor_temp_entity"))
async def onlyswitch(): await one("switch only", t_out=-15.0, drop=("heat_pump_power_entity", "heat_pump_mode_entity", "space_setpoint_entity", "dhw_setpoint_entity"))
async def past():
    """The pause ends while Home Assistant is down; it starts where no price covers now, and where the solver fails."""
    for solver in (False, True):
        r = await up(t_out=-15.0)
        await ask(r, w.Wish("pause", "house", None, r.now + 1 * H)); r.writes(); a = see(r)
        real = Rig._feed
        if solver: SOLVE["fail"] = True
        else:
            def feed(self, c):
                real(self, c)
                async def none(): c._prices = []; raise UpdateFailed("no price covers now")
                c._fetch_tibber_prices = none
            Rig._feed = feed
        try:
            await r.restart(90); b = see(r); await r.cycle(30); c = see(r)
        except Exception as e: b = type(e).__name__; c = {k.split(".")[1]: v[0] for k, v in r.act.items()}
        Rig._feed = real
        row("pause over while down,", "solver fails" if solver else "no prices", "| in it", a["force"], a["pump"], "| start", b, "|", c)
go(*[globals()[n] for n in ("sensor", "nosensor", "hold", "onlyswitch", "past")])
