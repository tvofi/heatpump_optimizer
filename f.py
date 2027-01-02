"""The reviewer's: nothing commanded yet (a restart, Off and on, a stale plan handed back, control just switched on) while the
pump is in hot water over capped heating steps. Caps as the plan carries them (dhw_room_kw). `found` is the value the number
holds before the first write. Counts minutes above the cap from minute 6 (the write limit's five) on."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from own import *
from dataclasses import replace
print("TREE", os.path.basename(os.getcwd()))
CAP = 2.4
KW["q"] = (1.0, 0.0); KW["qchg"] = (0.0, CAP)
def setfreq(r, v):
    s = r.hass.states.get(FREQ); r.hass.states.set(FREQ, FakeState(str(v), last_updated=s.last_updated, attributes=s.attributes))
def newcoord(r):
    old = r.coord; c = Coord(r.hass, r.entry); r.entry.runtime_data = r.coord = c
    c._mode = "auto"; c._optimization_result, c._last_optimization = old._optimization_result, old._last_optimization; r.learn(c)
def cell(name, states, caps, hook=None, found=40, frm=6, **k):
    def h(r, m, when):
        if when == "before" and m == 0:
            r.coord._optimization_result.dhw_room_kw = list(caps); setfreq(r, found)
        if hook: hook(r, m, when)
    r, w, _ = measure(name, states, hook=h, show=False, **k)
    hz = [float(s[FREQ]) for _, s in r.log]
    bad = [m for m in range(frm, len(hz)) if hz[m] / 20 > caps[m // 15] + 0.05]
    print(f"{name:66s} above cap {len(bad):3d} {bad[:1]}..{bad[-1:]} writes {w}")
n = 8; low = ["q"] * n; cap = [CAP] * n
for found in (40, 80, 100):
    cell(f"first start in the window, own charge 0-90, number at {found}", low, cap, found=found, how="ignores", own={0: "DHW", 90: "Heating"})
cell("null: same, pump in heating, number at 100", low, cap, found=100)
def dis(a, b):
    def hook(r, m, when):
        if when == "before" and m == 0:
            i = Coord.arbiter_inputs
            r._dis = lambda c: (lambda: replace(i(c), cycle_duty="dhw", disinfecting=True) if a <= r.mm() < b else i(c))
            r.coord.arbiter_inputs = r._dis(r.coord)
    return hook
cell("obedient pump, disinfection 0-90, number at 100", low, cap, found=100, hook=dis(0, 90))
def offon(a, b):
    def hook(r, m, when):
        if when == "before" and m == a: r.coord._mode = "off"
        if when == "before" and m == b: r.coord._mode = "auto"
    return hook
cell("number at 100 before; off 30-50; own charge 50-110", low, cap, found=100, hook=offon(30, 50), frm=56, every=5, how="ignores", own={0: "Heating", 50: "DHW", 110: "Heating"})
def stale(a, b):
    def hook(r, m, when):
        if when == "before" and m == a: r.coord._plan_is_stale = lambda: True
        if when == "before" and m == b: del r.coord._plan_is_stale
    return hook
cell("number at 100 before; plan stale 30-50; own charge 50-110", low, cap, found=100, hook=stale(30, 50), frm=56, every=5, how="ignores", own={0: "Heating", 50: "DHW", 110: "Heating"})
# Home Assistant down over the start of the window: a hard charge at 80 Hz, back in the capped steps
S2, C2 = ["partial", "chg", "chg"] + ["q"] * 6, [4.0] * 3 + [CAP] * 6
def down(a, b):
    def hook(r, m, when):
        if when != "before": return
        if m == a:
            r._keep = r.minute, r.cycle
        if m == b: newcoord(r); r.coord._optimization_result.dhw_room_kw = list(C2)
    return hook
class Down:  # minutes in which nothing of ours runs
    def __init__(s, a, b): s.a, s.b = a, b
_min = H.minute
def minute_down(a, b):
    async def minute(s, m):
        if a <= m < b:
            s.now = s.t0 + m * MIN; dt_util.freeze(s.now); s.hist.append((m, s.true)); s.truth = getattr(s, "truth", []) + [s.true]; return
        await _min(s, m)
    return minute
for a, b in ((40, 50), (47, 49), (0, 0)):
    H.minute = minute_down(a, b) if b else _min
    cell(f"charge 15 to 120, Home Assistant down {a}-{b}", S2, C2, hook=down(a, b) if b else None, frm=max(b + 6, 51), how="ignores", own={15: "DHW", 120: "Heating"})
H.minute = _min
