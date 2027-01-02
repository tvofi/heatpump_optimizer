"""own.py (the reviewer's): a pump with a duty of its own against what it reports. Oracle: the plan's arrays and the pump's true duty.
For each minute: Hz held, true duty, the plan's kW for that step. 20 Hz per kW. Run in a tree holding the finder's rig."""
import os, sys, random
sys.path[:0] = [os.getcwd() + "/dev/audit/rounds/round13/D16/s2"]
import rig as _r
from rig import *  # noqa
KW.update({"low": (1.0, 0), "hard": (4.0, 0), "chg": (0, 4.0), "chglow": (0, 1.0), "chg2": (0, 2.0)})
EN = {"options": list(OPTS["fork"])}

class H(Rig):
    """how: takes|ignores|raises|late|own ; report: true|late|wrong|none ; own: {minute: mode}"""
    def __init__(s, states, *, how="takes", late=0, own=None, report="true", rlate=0, numfail=(), opts=None, x=None, sensor=False, **k):
        s.how, s.late, s.own, s.report, s.rlate, s.q, s.true, s.hist = how, late, own or {}, report, rlate, [], "Heating", []
        s.numfail, s.failed, s.calls = numfail, [], []
        s.M = MODE
        super().__init__(states, extra={"compressor_freq_entity": FREQ, "freq_control_mode": "control", **(x or {})}, **k)
        if opts:
            st = s.hass.states.get(MODE); s.hass.states.set(MODE, FakeState(opts[0], last_updated=st.last_updated, attributes={"options": opts})); s.true = opts[0]
        s.learn(s.coord)
        s.refuse = s.ref
    @staticmethod
    def learn(c):
        c._learned.freq_map.recommend = lambda kw, lo, hi: min(max(20.0 * kw, lo), hi) if kw > 0 else None
        c._learned.observe_frequency = lambda *a: None
    def mm(s): return (s.now - T0).total_seconds() / 60
    def ref(s, e):
        if e == FREQ and int(s.mm()) in s.numfail: s.failed.append(int(s.mm())); return True
        if e == MODE: s.calls.append(int(s.mm()))
        return e == MODE and s.how == "raises"
    def put(s, e, v):
        if e == MODE and v != "unavailable":
            if s.how == "takes": s.true = v
            elif s.how == "late": s.q = [(s.mm() + s.late, v)]; return
            else: return
            s.show(); s.woke = True; return
        super().put(e, v)
    def show(s):
        v = {"true": s.true, "late": next((x for t, x in reversed(s.hist) if t <= s.mm() - s.rlate), "Heating"), "wrong": "Heating" if s.true == "DHW" else "DHW",
             "none": "unknown", "bogus": "Standby"}[s.report]
        o = s.hass.states.get(MODE)
        if o.state != v: Rig.put(s, MODE, v)
    async def minute(s, m):
        s.now = s.t0 + m * MIN; dt_util.freeze(s.now)
        for t, v in [q for q in s.q if q[0] <= m]: s.q = []; s.true = v
        if m in s.own: s.true = s.own[m]
        s.hist.append((m, s.true)); s.show()
        for e in ("sensor.tank", "sensor.ret", "sensor.sup", "sensor.power", "sensor.indoor", "sensor.outdoor"):
            o = s.hass.states.get(e); n = FakeState(o.state, last_updated=s.now, last_reported=s.now, attributes=o.attributes); s.hass.states.set(e, n)
        await super().minute(m)
        s.hist[-1] = (m, s.true); s.truth = getattr(s, "truth", []) + [s.true]

def measure(name, states, minutes=None, hook=None, show=True, **k):
    r = H(states, tank=k.pop("tank", 40.0), cycle_every=k.pop("every", 30), phase=k.pop("phase", 8), **k)
    n = minutes or 15 * len(states)
    r.run(n, after=hook)
    hz = [float(x[FREQ]) if x[FREQ] not in ("unavailable",) else 0 for _, x in r.log]
    w = [(int((t - r.t0).total_seconds() // 60), float(v)) for t, e, v, _ in r.sent if e == FREQ]
    step = [KW[states[m // 15]] for m in range(n)]
    duty = lambda a: "DHW" if a[1] > 0 >= a[0] else "Heating" if a[0] > 0 >= a[1] else None
    stand = [m for m in range(n) if duty(step[m]) and r.truth[m] in ("DHW", "Heating") and r.truth[m] != duty(step[m]) and abs(hz[m] - 20 * sum(step[m])) < 1]
    lack = [m for m in range(n) if duty(step[m]) == r.truth[m] and abs(hz[m] - 20 * sum(step[m])) >= 1]
    over = [m for m in range(n) if sum(step[m]) and hz[m] > 20 * sum(step[m]) + 1]
    run = best = 0
    for m in range(n):
        run = run + 1 if m in set(over) else 0; best = max(best, run)
    gaps = [b[0] - a[0] for a, b in zip(w, w[1:])]
    nonf = [(int((t - r.t0).total_seconds() // 60), e, str(v)) for t, e, v, _ in r.sent if e != FREQ]
    if show:
        print(f"{name:58s} stand {len(stand):3d} lack {len(lack):3d} above-plan {len(over):3d} (longest {best}) writes {len(w)} mingap {min(gaps, default=None)} modecalls {len(r.calls)} other {len(nonf)}")
        if os.environ.get("ALL"): print("      ", w[:20])
    return r, w, nonf
