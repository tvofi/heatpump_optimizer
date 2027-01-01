"""Which rule keeps an open window out of the learned heat-loss scale, and what each costs a house that must learn.

METRIC: the house scale's move over an 8 h opening (x1.00 closed is the null), and the days a house whose true loss is 1.3 times the
configured takes to come within 5 %. Drives the finder's rig (D7-s2 m3_learner_freeze.Rig), i.e. the delivered learner.
COMMAND (base export, harness in place): PYTHONPATH=tests/hastub python3 window.py open|converge <rule> [--round 0.1]
RULES: base; hold = folds wait while the detector's statistic is above zero, dropped on a trip; bound = an older learner's step is
  bounded at D from its present value; hold+bound.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
import sys
from multiprocessing import Pool
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import numpy as np
import m3_learner_freeze as M
from heatpump_optimizer import fabric_learning as F, thermal_learning as T

D, YOUNG = float(os.environ.get("D", 0.1)), 114
ROUND = float(sys.argv[sys.argv.index("--round") + 1]) if "--round" in sys.argv else 0.0


def rule(name, L):
    real = T.fold_house_heat_loss_step
    queue = []

    def bounded(moments, scale, profile, params, at, residual, dT, dt, **kw):
        got = real(moments, scale, profile, params, at, residual, dT, dt, **kw)
        if got is None or "bound" not in name or L.house_heat_loss_samples < YOUNG: return got
        top = F.HOUSE_LOSS_ALPHA * D * dt / 0.5
        return got[0], float(scale + np.clip(got[1] - scale, -top, top)), got[2]

    def held(moments, scale, *a, **kw):
        if "hold" not in name or L.house_heat_loss_samples < YOUNG: return bounded(moments, scale, *a, **kw)
        got = bounded(moments, scale, *a, **kw)
        if got is None: return None
        queue.append(got[1] - scale)
        if L.vent_cusum.tripped: queue.clear()
        if L.vent_cusum.stat > 0.0: return got[0], scale, got[2]
        move = sum(queue); queue.clear()
        return got[0], scale + move, got[2]
    T.fold_house_heat_loss_step = held


def rig(name, true=1.0):
    r = M.Rig(); L = r.co._learned; rule(name, L)
    if true != 1.0: r.truth.params.heat_loss_coefficient *= true
    if ROUND:
        put = r.put
        def rounded(t):
            put(t); r.co.hass.states.set("sensor.indoor", M.FakeState(f"{round(r.state.room_temperature / ROUND) * ROUND:.2f}", last_updated=t, unit="°C"))
        r.put = rounded
    return r, L


def opening(a):
    name, size, seed = a; rng = np.random.default_rng(seed); r, L = rig(name)
    heat = lambda: float(np.clip(r.hold() * rng.uniform(.4, 1.6), .9, 5.0))
    for _ in range(130): r.cycle(); r.interval(heat())
    r.cycle(); s0, trip = L.house_heat_loss_scale, None
    for i in range(16):
        q = heat(); r.wind = (size - 1.0) / r.truth.params.wind_sensitivity; r.interval(q); r.wind = 0.0; r.cycle()
        if L.vent_cusum.tripped and trip is None: trip = i + 1
    end = L.house_heat_loss_scale - s0
    for _ in range(12): r.interval(heat()); r.cycle()
    return size, end, L.house_heat_loss_scale - s0, trip


def converge(a):
    name, true, seed = a; rng = np.random.default_rng(seed); r, L = rig(name, true); near = None; xs = []
    L.house_heat_loss_samples = YOUNG  # an established learner whose house changed
    for i in range(480):
        r.cycle(); r.interval(float(np.clip(r.hold() * rng.uniform(.4, 1.6), .9, 5.0)))
        x = L.house_heat_loss_scale; xs.append(x)
        if near is None and abs(x / true - 1) < 0.05: near = (i + 1) / 48
    return true, near, float(np.mean(xs[-96:])), float(np.std(xs[-96:]))


if __name__ == "__main__":
    cmd, name = sys.argv[1:3]
    with Pool(2) as p:
        if cmd == "open":
            got = p.map(opening, [(name, s, k) for s in (1.0, 1.75, 2.2, 2.8) for k in range(4)], chunksize=1)
            for s in (1.0, 1.75, 2.2, 2.8):
                g = [x for x in got if x[0] == s]
                print(f"RESULT {name} round={ROUND} opening x{s} moved={np.mean([x[1] for x in g]):+.4f} six_hours_later={np.mean([x[2] for x in g]):+.4f} trips={[x[3] for x in g]}")
        else:
            got = p.map(converge, [(name, t, k) for t in (1.0, 1.3) for k in range(2)], chunksize=1)
            for t in (1.0, 1.3):
                g = [x for x in got if x[0] == t]
                print(f"RESULT {name} round={ROUND} true x{t} days_to_5pct={[x[1] and round(x[1], 1) for x in g]} end={np.mean([x[2] for x in g]):.4f} spread={np.mean([x[3] for x in g]):.4f}")
