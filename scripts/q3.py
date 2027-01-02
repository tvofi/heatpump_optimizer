"""A plan let go, across a reload and a restart, in an outage of prices and with a failing solver."""
from common import *
async def one(what, solver, again):
    r = await up()
    if what == "away": await r.call("set_away", {"active": True, "return_time": (r.now + 40 * M).isoformat()}); await r.settle()
    if what == "pause": await ask(r, w.Wish("pause", "house", None, r.now + 40 * M))
    if solver: SOLVE["fail"] = True
    else:
        real = Rig._feed
        def feed(self, c):
            real(self, c)
            async def none():
                c._prices = []; raise UpdateFailed("no price covers now")
            c._fetch_tibber_prices = none
        Rig._feed = feed; no_prices(r)
    try:
        await r.cycle(25); a = see(r)
        await r.cycle(20); b = see(r); r.writes()
        r.now += M
        try:
            await (r.reload() if again == "reload" else r.restart(2))
        except Exception as e: row("   setup raised", type(e).__name__, str(e)[:100])
        c = see(r) if getattr(r.entry, "runtime_data", None) else {"pump": {k.split(".")[1]: v[0] for k, v in r.act.items()}}; wr = W(r)
        d = None
        if getattr(r.entry, "runtime_data", None):
            await r.cycle(30); d = see(r); wr2 = W(r)
            for _ in range(4): await r.cycle(30)
            e = see(r)
    finally:
        if not solver: Rig._feed = real
    row("##", what, "solver fails" if solver else "no prices", again)
    row("  before end", a); row("  after end ", b); row("  after", again, c, "writes", wr)
    if d: row("  a cycle on", d, "writes", wr2[:6]); row("  2.5 h on  ", e)
async def reload_():
    for what in ("away", "nothing"):
        for s in (False, True): await one(what, s, "reload")
async def restart_():
    for what in ("away", "nothing"):
        for s in (False, True): await one(what, s, "restart")
go(reload_, restart_)
