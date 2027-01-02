"""Shared by this review's scripts: the finder's rig, the designer's fast solve and the three later kinds as rows."""
import os, sys, json
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from dataclasses import replace as _r
from homeassistant.helpers.update_coordinator import UpdateFailed
from heatpump_optimizer import boost, coordinator as cmod, off_restore, optimizer as opt, work
try:
    from heatpump_optimizer import wishes as w
except ImportError:
    w = None
M, H = timedelta(minutes=1), timedelta(hours=1)
SOLVE = {"fail": False}
async def quick(_hass, optimizer, inputs, *_a, **_k):
    if SOLVE["fail"]:
        raise RuntimeError("solver")
    return opt.optimize_in_process(optimizer, _r(inputs, limits=_r(inputs.limits, work_budget=work.LEAST_UNITS / 4)))
cmod._await_optimize = quick
if w is not None:
    w.ON_PLAN = "plan"
    w.KINDS["pause"] = w.Kind(w.ON_HOUSE, mode="off", waits=())
    w.KINDS["room"] = w.Kind(w.ON_PLAN, endless=True, waits=(w.OFF, w.PAUSE, w.AWAY, w.BLOCK, w.BOOST), figures=("value",))
    w.KINDS["hot_water_by"] = w.Kind(w.ON_PLAN, wakes=H, waits=(w.OFF, w.PAUSE, w.BLOCK), figures=("value",))
def row(*a): print("RESULT", *a, flush=True)
def W(r): return [(d[:3], x.get("value", x.get("option", s))) for d, s, x in r.writes()]
def see(r):
    d = r.c.data or {}; a = d.get("current_action") or {}
    return dict(chosen=r.c.mode, force=getattr(r.c, "plan_mode", None), a=a.get("mode"), kw=round(a.get("power") or 0, 2), dhw=round(a.get("dhw_power") or 0, 2), away=d.get("away_active"),
                pump={k.split(".")[1]: v[0] for k, v in r.act.items()}, holds=sorted(off_restore.diagnostics(r.entry).get("armed", [])), stale=r.c._plan_is_stale())
def no_prices(r):
    async def none():
        r.c._prices = []
        raise UpdateFailed("no price covers now")
    r.c._fetch_tibber_prices = none
async def ask(r, wish):
    old = w.book_of(r.c).put(wish)
    await boost.persist(r.c); await r.c._mode_moved(); await r.c.async_request_refresh(); await r.settle()
    return [(x.kind, x.target, x.value) for x in old]
K = dict(drop=("heat_pump_power_entity",), price=lambda t: 1.0)
async def up(**k):
    fresh(); SOLVE["fail"] = False
    r = Rig(**{**K, **k}); await r.start(); await r.cycle(30, 2); r.writes(); return r
def go(*fs):
    async def main():
        for f in fs:
            if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
                try: await f()
                except Exception:
                    import traceback; traceback.print_exc()
    asyncio.run(main())
