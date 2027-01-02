"""The reviewer's: a pump that takes every mode, a disinfection the optimizer holds (LegionellaGuard.holding, its own cycle_duty
path) over capped heating steps, and no frequency commanded yet. The number stands at 100 Hz, the owner's own value.
Cap 2.4 kW (48 Hz), steps of 1 kW. Minutes above the cap, counted once the five-minute write limit is over."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from own import *
print("TREE", os.path.basename(os.getcwd()))
CAP = 2.4; KW["q"] = (1.0, 0.0)
from heatpump_optimizer import legionella as L
G = next(v for v in vars(L).values() if isinstance(v, type) and "holding" in vars(v) and "cycle_duty" in vars(v))
WIN = {}
G.holding = property(lambda s: WIN["a"] <= WIN["r"].mm() < WIN["b"] if "r" in WIN and hasattr(WIN["r"], "t0") else False)
def setfreq(r, v):
    s = r.hass.states.get(FREQ); r.hass.states.set(FREQ, FakeState(str(v), last_updated=s.last_updated, attributes=s.attributes))
def cell(name, a, b, frm, found=100, room=True, hook=None, n=8, end=None, **k):
    WIN.clear(); WIN.update(a=a, b=b)
    def h(r, m, when):
        WIN["r"] = r
        if when == "before" and m == 0:
            if room: r.coord._optimization_result.dhw_room_kw = [CAP] * n
            setfreq(r, found)
        if hook and when == "before": hook(r, m)
    r, w, _ = measure(name, ["q"] * n, hook=h, show=False, every=int(os.environ.get("EV", 5)), phase=int(os.environ.get("PH", 8)), **k)
    hz = [float(s[FREQ]) for _, s in r.log]; duty = [m for m in range(frm, end or b) if r.truth[m] == "DHW"]
    bad = [m for m in duty if hz[m] / 20 > CAP + 0.05]
    print(f"{name:58s} above cap {len(bad):3d} of {len(duty):3d} minutes in hot water; writes {w}")
def off(x, y):
    def f(r, m):
        if m == x: r.coord._mode = "off"
        if m == y: r.coord._mode = "auto"
    return f
def stale(x, y):
    def f(r, m):
        if m == x: r.coord._plan_is_stale = lambda: True
        if m == y: del r.coord._plan_is_stale
    return f
def restart(x):
    def f(r, m):
        if m == x:
            old = r.coord; c = Coord(r.hass, r.entry); r.entry.runtime_data = r.coord = c; c._mode = "auto"
            c._optimization_result, c._last_optimization = old._optimization_result, old._last_optimization; r.learn(c); setfreq(r, 100)
    return f
cell("null: no disinfection", 0, 0, 6, end=90)
cell("first start, or control just switched on", 0, 90, 6)
cell("same, the number at 40 Hz: null", 0, 90, 6, found=40)
cell("plan stale 20-40 (the restore hands 100 back)", 10, 100, 46, hook=stale(20, 40))
cell("Off 20-40 (the restore hands 100 back)", 10, 100, 46, hook=off(20, 40))
cell("reload at 20, the number handed back", 10, 100, 26, hook=restart(20))
cell("running since before the disinfection", 30, 100, 36)
