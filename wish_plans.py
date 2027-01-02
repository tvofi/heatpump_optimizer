"""What a wish does to the plan, through the configuration's own field (``OptimizationConfig.asked``).

Every scenario of tests/golden.py moved to start at 16:00, and a house of three zone groups, one without an
emitter. Per wish: room and price against the same house without it, and the day's saving as shown.
  on <until>     room 19-22 h with / without the wish, the first hour within half a degree, the warmest room
  after          room of the later hours with / without
  cost, kwh      predicted cost and bought energy, the wish less the plan without it
  saving         the plan's own 24 h saving with the wish, the same with the start's heat valued at the start's own target, without the wish
Run: PYTHONPATH=tests:tests/hastub python3 wish_plans.py [--shard i/n] [--arms a,b] [--only name,name] [--ablate x]
  --ablate end      the end's target stays the schedule's for a wish that outlasts the plan
  --ablate none     nothing (the default is the prototype as it is)
"""
import logging, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
from dataclasses import replace
from datetime import datetime, timedelta
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.comfort_floor import HOUSE, Asked

START = datetime(2026, 1, 15, 16)
G.START = START
C = O.HeatPumpOptimizer
ORIG, GAP = C.optimize, C._start_gap_cost
TEN = START.replace(hour=22)
#: arm -> (degrees from the schedule's target in force at the start, until)
ARMS = {
    "up_tonight": (1.5, TEN), "half_tonight": (0.5, TEN), "up_morning": (1.5, TEN + timedelta(hours=9)), "up_stays": (1.5, None),
    "down_tonight": (-1.5, TEN), "down_stays": (-1.5, None), "half_down_stays": (-0.5, None), "same": (0.0, None),
}


def solve(name, arm, budget=None):
    box = {"alt": 0.0}

    def gap(self, state, weather, targets, prices, outdoor, caps, *rest):
        """The start's side as it is, and with its heat valued up to the target of the first step."""
        cost = GAP(self, state, weather, targets, prices, outdoor, caps, *rest)
        first = O._baseline_target(targets, 0, self.target)
        own = O.zone_caps(self.model.params, first, float(np.mean(outdoor)), None)
        box["alt"] = GAP(self, state, weather, targets, prices, outdoor, {k: max(v, own.get(k, v)) for k, v in caps.items()}, *rest) - cost
        return cost

    def opt(self, *, inputs):
        config, when = self.config, inputs.start_time or START
        if arm is not None:
            by, until = ARMS[arm]
            now = config.get_comfort_temp(when.hour + when.minute / 60.0, when)
            box["wish"] = min(now + by, config.max_temp)
            if until is not None and when.tzinfo is not None:
                until = until.replace(tzinfo=when.tzinfo)
            self.config = replace(config, asked={HOUSE: Asked(now + by, until)})
        if budget is not None:
            inputs = replace(inputs, limits=replace(inputs.limits, work_budget=budget))
        t0 = time.process_time()
        try:
            r = ORIG(self, inputs=inputs)
        finally:
            self.config = config
        n, dt = len(r.power_schedule), self.config.dt_hours
        airs = (list(r.zone_temps.values()) if r.zone_temps else
                [r.upper_temp_trajectory, r.lower_temp_trajectory] if self.model.params.several_zones else [r.room_temp_trajectory])
        box.update(s=time.process_time() - t0, cost=r.predicted_cost, saved=r.predicted_savings, kwh=float(np.sum(r.power_schedule) * dt),
                   starts=r.compressor_starts, air=np.array([np.asarray(a, float)[1:n + 1] for a in airs if a and len(a) > n]), dt=dt,
                   dhw=float(np.min(r.dhw_temp_trajectory)) if r.dhw_temp_trajectory else float("nan"), dhwb=r.dhw_breach_cost,
                   spent=getattr(r, "work_spent", 0), power=np.array(r.power_schedule, float))
        return r

    C.optimize, C._start_gap_cost = opt, gap
    try:
        G.capture(name, G.SCENARIOS[name])
    except (SystemExit, Exception) as e:
        box.setdefault("err", repr(e)[:80])
    finally:
        C.optimize, C._start_gap_cost = ORIG, GAP
    return box


def row(name, arm, b, base):
    air, dt = b["air"], b["dt"]
    k = min(int(6.0 / dt), air.shape[1])
    late = slice(k // 2, k)
    up = ARMS[arm][0] >= 0
    worst = air.min(axis=0) if up else air.max(axis=0)
    near = np.nonzero(worst >= b["wish"] - 0.5 - 1e-6 if up else worst <= b["wish"] + 0.5 + 1e-6)[0]
    f = lambda v: f"{v:.2f}"
    same = float(np.max(np.abs(b["power"] - base["power"])))
    print("ROW", name, arm, f(b["wish"]), f(air[:, late].mean()), f(base["air"][:, late].mean()), f((near[0] + 1) * dt) if len(near) else "-", f(air.max()),
          f(air[:, k:].mean()) if air.shape[1] > k else "-", f(base["air"][:, k:].mean()) if air.shape[1] > k else "-",
          f(b["cost"] - base["cost"]), f(base["cost"]), f(b["kwh"] - base["kwh"]), f(b["saved"]), f(b["saved"] + b["alt"]), f(base["saved"]), b["starts"], base["starts"],
          f(b["dhw"]), f(base["dhw"]), f(b["dhwb"] - base["dhwb"]), f(b["s"]), f(base["s"]), f"{same:.1e}", sep="\t", flush=True)


if __name__ == "__main__":
    a = sys.argv
    i, n = map(int, a[a.index("--shard") + 1].split("/")) if "--shard" in a else (0, 1)
    arms = a[a.index("--arms") + 1].split(",") if "--arms" in a else ["up_tonight", "half_tonight", "up_stays", "down_tonight", "down_stays"]
    names = a[a.index("--only") + 1].split(",") if "--only" in a else list(G.SCENARIOS)
    print("HEAD name arm wish late base_late reach_h top after base_after cost_added base_cost kwh_added saved saved_start_target base_saved starts base_starts dhw_low base_dhw_low dhw_breach_added s base_s power_moved", flush=True)
    for name in names[i::n]:
        base = solve(name, None)
        if "air" not in base or not base["air"].size:
            print("SKIP", name, {k: v for k, v in base.items() if k != "power"}, flush=True); continue
        for arm in arms:
            b = solve(name, arm)
            if "air" not in b:
                print("SKIP", name, arm, b.get("err"), flush=True); continue
            row(name, arm, b, base)
    print("END")
