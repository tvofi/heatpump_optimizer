"""Comfort with Away, and the plan goes stale: who lets go? Auto with Away beside it as the control."""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost, off_restore, coordinator as cmod
M = timedelta(minutes=1)


def view(r):
    d = r.c.data or {}
    a = d.get("current_action") or {}
    return dict(mode=d.get("mode"), act=d.get("away_active"), set=a.get("setpoint"), kw=a.get("power"), a=a.get("mode"), disp=a.get("displace_value"), stale=d.get("plan_stale"), let_go=cmod._plan_let_go(r.c),
                armed=sorted(off_restore.diagnostics(r.entry).get("armed", {}) if isinstance(off_restore.diagnostics(r.entry).get("armed", {}), (dict, list)) else []))


async def one(mode, how):
    fresh()
    r = Rig(t_out=-3.0); await r.start(); await r.cycle(30)
    if mode != "auto":
        await r.call("set_mode", {"mode": mode}); await r.settle(); await r.cycle(30)
    await r.call("set_away", {"active": True}); await r.settle(); await r.cycle(30)
    before = view(r); r.writes()
    real = cmod._await_optimize
    async def bad(*a, **k):
        raise RuntimeError("solver down")
    if how in "solve":
        cmod._await_optimize = bad
    log = []
    try:
        for k in range(8):
            await r.cycle(30)
            log.append((30 * (k + 1), view(r)["stale"], view(r)["let_go"], r.writes()))
    finally:
        cmod._await_optimize = real
    print(f"RESULT {mode}+away, {how} fails: before {before}")
    for row in log:
        print("   ", row)
    print("    after:", view(r), "pump:", {k: v[0] for k, v in r.act.items()}, "err", r.errors[:2], flush=True)


async def main():
    for mode in ("auto", "comfort", "boost"):
        await one(mode, "solve")
asyncio.run(main())
