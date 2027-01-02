"""What a wish does to the plan of each golden house, for each way of laying it into the comfort band.

Every scenario of tests/golden.py, moved to start at 16:00. A wish is laid into the per-step band that one solve
holds, until 22:00 or for the whole plan; nothing else changes. Ways:
  target   the target alone                 shift    the floor moved as far as the target
  gapX     the floor X K under the wish     ceilX    the ceiling X K over the wish
A wish over the schedule's target never lowers the floor; one under it never raises it.
Run: PYTHONPATH=tests:tests/hastub python3 wish_houses.py --shard i/n [--arms a,b] [--only name,name]
"""
import logging, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
from dataclasses import replace
from datetime import datetime
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.comfort_floor import BAND_GAP_C

G.START = datetime(2026, 1, 15, 16)
C = O.HeatPumpOptimizer
ORIG, BOUNDS = C.optimize, C._build_comfort_bounds
EVENING = 6.0
#: arm -> (how far the wish is from the target, how it is laid, hours it lasts)
ARMS = {
    "up_target": (1.5, "target", EVENING), "up_shift": (1.5, "shift", EVENING), "up_gap1": (1.5, "gap1.0", EVENING),
    "up_gap05": (1.5, "gap0.5", EVENING), "up_gap025": (1.5, "gap0.25", EVENING), "up_half": (0.5, "gap0.5", EVENING),
    "up_half025": (0.5, "gap0.25", EVENING), "up_stays": (1.5, "gap0.5", 1e9),
    "down_target": (-1.5, "target", EVENING), "down_ceil1": (-1.5, "ceil1.0", EVENING), "down_ceil05": (-1.5, "ceil0.5", EVENING),
    "down_stays": (-1.5, "ceil0.5", 1e9),
}


def laid(how, by, hours, dt, targets, lows, highs):
    """The three series with the wish in them. ``by`` from the day's target."""
    targets, lows, highs = (np.array(a, float) for a in (targets, lows, highs))
    on = np.arange(targets.shape[-1]) * dt < hours
    wish = np.minimum(targets.max() + by, highs)
    if by < 0:
        floor = np.minimum(lows, wish - BAND_GAP_C)
    elif how.startswith("gap"):
        floor = np.maximum(lows, np.minimum(wish - float(how[3:]), highs - BAND_GAP_C))
    else:
        floor = lows if how == "target" else np.minimum(lows + (wish - targets), highs - BAND_GAP_C)
    top = np.minimum(highs, wish + float(how[4:])) if how.startswith("ceil") else highs
    return np.where(on, wish, targets), np.where(on, floor, lows), np.where(on, top, highs), wish


def solve(name, arm):
    box = {}

    def bounds(self, *a, **k):
        t, lo, hi, why = BOUNDS(self, *a, **k)
        box["t"], box["lo"] = np.array(t, float), np.array(lo, float)
        if arm is None:
            return t, lo, hi, why
        by, how, hours = ARMS[arm]
        t, lo, hi, wish = laid(how, by, hours, self.config.dt_hours, t, lo, hi)
        box["wish"], box["lo"] = wish, lo
        return t, lo, hi, why

    def opt(self, *, inputs):
        C._build_comfort_bounds = bounds
        config = self.config
        if arm is not None and ARMS[arm][2] > 48 and not config.zones:
            self.config = replace(config, target_temp=min(config.target_temp + ARMS[arm][0], config.max_temp))
        t0 = time.process_time()
        try:
            r = ORIG(self, inputs=inputs)
        finally:
            self.config = config
            C._build_comfort_bounds = BOUNDS
        n, dt = len(r.power_schedule), self.config.dt_hours
        airs = ([v for v in r.zone_temps.values()] if r.zone_temps else
                [r.upper_temp_trajectory, r.lower_temp_trajectory] if self.model.params.several_zones else [r.room_temp_trajectory])
        box.update(s=time.process_time() - t0, cost=r.predicted_cost, deferred=r.deferred_energy_cost, saved=r.predicted_savings,
                   starts=r.compressor_starts, kwh=float(np.sum(r.power_schedule) * dt), peak=float(np.max(r.power_schedule)),
                   air=np.array([np.asarray(a, float)[1:n + 1] for a in airs if a and len(a) > n]), dt=dt,
                   dhw=float(np.min(r.dhw_temp_trajectory)) if r.dhw_temp_trajectory else float("nan"), dhwb=r.dhw_breach_cost)
        return r

    C.optimize = opt
    try:
        G.capture(name, G.SCENARIOS[name])
    except (SystemExit, Exception) as e:
        box.setdefault("err", repr(e)[:80])
    finally:
        C.optimize, C._build_comfort_bounds = ORIG, BOUNDS
    return box


def row(name, arm, b, base):
    air, dt = b["air"], b["dt"]
    k = min(int(EVENING / dt), air.shape[1])
    late = slice(k // 2, k)
    wish = float(np.max(b["wish"])) if "wish" in b else float("nan")
    near = np.nonzero(air.min(axis=0)[:k] >= wish - 0.5)[0] if "wish" in b else []
    reach = f"{(near[0] + 1) * dt:.2f}" if len(near) else "-"
    after = air[:, k:]
    f = lambda v: f"{v:.3f}"
    print("ROW", name, arm, f(wish), reach, f(air[:, late].mean()), f(base["air"][:, late].mean()), f(air[:, late].min()), f(air[:, :k].max()),
          f(after.mean()) if after.size else "-", f(base["air"][:, k:].mean()) if after.size else "-",
          f(b["cost"] + b["deferred"]), f(base["cost"] + base["deferred"]), f(b["saved"]), f(base["saved"]), b["starts"], base["starts"],
          f(b["dhw"]), f(base["dhw"]), f(b["dhwb"] - base["dhwb"]), f(b["peak"]), f(base["peak"]), f(b["s"]), f(base["s"]), sep="\t", flush=True)


if __name__ == "__main__":
    a = sys.argv
    i, n = map(int, a[a.index("--shard") + 1].split("/")) if "--shard" in a else (0, 1)
    arms = a[a.index("--arms") + 1].split(",") if "--arms" in a else list(ARMS)
    names = a[a.index("--only") + 1].split(",") if "--only" in a else list(G.SCENARIOS)
    print("HEAD name arm wish reach_h mean_late base_late low_late top mean_after base_after cost base_cost saved base_saved starts base_starts dhw_low base_dhw_low dhw_breach_added peak base_peak s base_s", flush=True)
    for name in names[i::n]:
        base = solve(name, None)
        if "air" not in base:
            print("SKIP", name, base, flush=True); continue
        for arm in arms:
            b = solve(name, arm)
            if "air" not in b:
                print("SKIP", name, arm, b.get("err"), flush=True); continue
            row(name, arm, b, base)
    print("END")
