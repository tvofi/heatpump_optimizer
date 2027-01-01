"""V2 of D17-s3-74. Metric: manual_plan_released events on the bus for one override, through the real coordinator and the real listener, when
nothing happens (null), when the mode goes off and back, on a failed update (no prices), on a reload and on a restart; and, per state, whether
the published payload carries the manual_plan key. --perturb: an absent key leaves the state alone; the repeats must go to 0. Baseline 9b111749."""
from common import *  # noqa: F403
from heatpump_optimizer import notifier as nt
LOG = []; _h = nt.Notifier.handle


def handle(self, data):
    LOG.append("manual_plan" in data); return _h(self, data)


nt.Notifier.handle = handle
if "--perturb" in sys.argv:  # an absent key leaves the detector's state alone, as _plan does
    _m = nt._manual; nt._DETECTORS = tuple((p, (lambda d: None if "manual_plan" not in d else _m(d)) if f is _m else f) for p, f in nt._DETECTORS)



async def one(tag, do):
    fresh(); r = Rig(price=lambda t: .8, t_out=-5.0); await r.start(); r.hass.fired = []; seen = []
    def take():
        x = [d for t, d in r.hass.fired if "manual_plan_released" in t]; r.hass.fired = []; return len(x)
    await r.call("apply_manual_plan", {"space_slots": [], "expires_at": (r.now + timedelta(hours=19)).isoformat()}); await r.settle(); n0 = take(); key = lambda: "manual_plan" in (r.c.data or {})  # noqa: E731
    seen.append(key()); await do(r, lambda: seen.append(key())); seen.append(key()); res(f"{tag}_first", n0, "count"); res(f"{tag}_repeat", take(), "count"); print(f"  {tag}: key present {seen}; in each handled payload {LOG}")


async def null(r, s): await r.cycle(15, 3)
async def offon(r, s): await r.call("set_mode", {"mode": "off"}); await r.settle(); s(); await r.cycle(15); await r.call("set_mode", {"mode": "auto"}); await r.settle()
async def reload_(r, s): r.now += timedelta(minutes=5); await r.reload(); s(); await r.cycle(15)
async def restart(r, s): f = r.hass.fired; await r.restart(5); s(); await r.cycle(15)
async def noprice(r, s):
    p, r.price = r.price, None; await r.cycle(15, 2); s(); r.price = p; await r.cycle(15, 2)

go({k: (lambda k=k, f=f: one(k, f)) for k, f in {"null": null, "offon": offon, "reload": reload_, "restart": restart, "noprice": noprice}.items()})
