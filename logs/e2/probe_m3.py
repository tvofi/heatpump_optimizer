import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *

def rows(day_offset):
    base = T0.replace(hour=0) + timedelta(days=day_offset)
    return [{"starts_at": (base + timedelta(hours=h)).isoformat(), "total": 1.0 + day_offset, "level": None} for h in range(24)]

async def scenario(label, held, fetched):
    c = coordinator()
    c._prices = held
    async def pull(*a, **k):   # the network boundary
        return "ok", fetched
    co.pull_prices = pull
    co.async_get_clientsession = lambda hass: None
    try:
        res = f"returned {await c._fetch_tibber_prices()!r}"
    except Exception as err:
        res = f"raised {type(err).__name__}: {err}"
    show(f"{label} fetch", res)
    show(f"{label} prices held after: first row, outage cycles", (c._prices[0]["starts_at"] if c._prices else None, c._tibber_outage_cycles))
    s = tried(lambda: c._price_series(96, T0.replace(hour=0), 48))
    show(f"{label} price at now", s if s is None or isinstance(s, str) else (float(s[0][0]), bool(s[1][0])))

run(scenario("FEED AHEAD, held covers now", rows(0), rows(1)))
run(scenario("FEED AHEAD, nothing held", [], rows(1)))
run(scenario("ORDINARY", rows(0), rows(0)))
