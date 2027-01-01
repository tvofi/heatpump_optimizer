"""D0.M6 MPC masking and realised closed loops (round 13, D0-s2).

METRIC, mode `mask` (one re-plan): from a cell's start state execute the first --replan steps of (a) production's plan and
  (b) the race's challenger plan on the plant, then let PRODUCTION re-plan from both states over the same horizon length;
  masked_gap = [money(a) + V(a)] - [money(b) + V(b)], SEK, V as race.py. Below 0.05 SEK the gap is masked.
METRIC, mode `loop`: --days days re-planned every --replan steps by production and by production plus seeds (race.py's
  structured seeds and the previous challenger plan); realised_gap = J(prod) - J(seeded), J = executed money + objective_value
  of production's plan from the end state, solved at ftol 1e-9 in both arms (its hot-water breach, over 1000 SEK per K and step, beside it as togo_breach); plus below/above (degree-hours outside the band executed) and starts.
  --arm hop seeds with race.py's `hop` (production's plan, two block swaps, the previous challenger plan; ftol 1e-9).
  --arm dhw replaces the seeded arm by production's solve plus dhwmove.py's exchange of hot-water steps at every re-plan.
  The plant is the cell's own model, heat loss x --plant-error. Each executed step carries the plan's own
  `valve_target_schedule` entry (round 11's loop omitted it). From the second solve on, `_prev_shipped_plan` holds the last
  plan, as `solve_pipeline.SolvePipeline._optimizer` sets it.
COMMAND: python3 dev/audit/rounds/round13/D0/s2/mpc.py --mode mask|loop --cells C1,C2 [--replan 2] [--days 1]
  [--plant-error 1.25] [--shard I/N] [--out FILE]      (export root, PYTHONPATH=tests/hastub)
INSTRUMENTED heatpump_optimizer.optimizer:_multi_start_minimize (challenger), HeatPumpOptimizer.optimize (both)
PERTURBATION --perturb noseeds: both arms are production; every gap must read 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894  MACHINE cloud container, 4 vCPU x86_64, Linux 6.18
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, copy, json, sys, time  # noqa: E401,E402
from datetime import timedelta  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import dhwmove, racelib as R  # noqa: E401,E402
from profiles import prices as price_of, weather as weather_of  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, WalkTrail, WeatherSeries  # noqa: E402

START = R.START


class House:
    """One cell's feeds tiled over the run, its plant, and its solves."""

    def __init__(self, cell, days, error):
        self.c, self.b = R.L.parse(cell), R.L.build(cell)
        n = int((days + 2) * 96) + self.c["hours"] * 4
        tile = lambda a: np.tile(np.asarray(a, float), n // len(a) + 1)[:n]  # noqa: E731
        self.p = tile(price_of(self.c["price"], START))
        self.w = [tile(a) for a in weather_of(self.c["weather"], START)]
        params = copy.deepcopy(self.b["optimizer"].model.params)
        for k in ("heat_loss_coefficient", "upper_floor_heat_loss", "lower_floor_heat_loss"):
            setattr(params, k, getattr(params, k) * error)
        self.plant, self.cfg, self.n = ThermalModel(params), self.b["optimizer"].config, self.c["hours"] * 4

    def problem(self, state, k, prev=None):
        sl = slice(k, k + self.n)
        b = {**self.b, "prices": self.p, "outdoor": self.w[0], "wind": self.w[1], "rain": self.w[2], "solar": self.w[3]}
        opt = R.om.HeatPumpOptimizer(ThermalModel(self.b["optimizer"].model.params), self.cfg)
        if prev is not None:
            opt._prev_shipped_plan = np.asarray(prev, float).copy()
        inp = R.L.inputs_of(b, state=state, start=START + timedelta(hours=k * R.DT), sl=sl)
        return opt, inp

    def solve(self, state, k, prev=None, seeds=(), ftol=None):
        return R.run(*self.problem(state, k, prev), seeds, ftol)[0]

    def execute(self, state, k, s, d, valve):
        """`len(s)` steps from `state` at step k: (end state, money, below, above)."""
        m, sl = len(s), slice(k, k + len(s))
        trail = WalkTrail()
        t = self.plant.simulate_trajectory_with_dhw(
            state, np.asarray(s, float), np.asarray(d, float),
            WeatherSeries(outdoor_temps=self.w[0][sl], wind_speeds=self.w[1][sl], precipitation=self.w[2][sl],
                          solar_radiation=self.w[3][sl]),
            step_hours=np.array([(START.hour + (k + i) * R.DT) % 24 for i in range(m)]), dt_hours=R.DT,
            valve_targets=None if valve is None or not len(valve) else np.asarray(valve, float)[:m], trail=trail)
        zones = (t[2], t[3]) if self.c["two_zone"] else (t[0],)
        below = above = 0.0
        for z in zones:
            for i in range(m):
                lo, hi = self.cfg.get_temp_bounds((START.hour + (k + i + 1) * R.DT) % 24)[:2]
                below += max(0.0, lo - z[i + 1]) * R.DT
                above += max(0.0, z[i + 1] - hi) * R.DT
        return trail.states[-1], float(np.sum((np.asarray(s) + np.asarray(d)) * self.p[sl]) * R.DT), below, above

    def seeds(self, k, r, extra=None):
        s, _ = R.plan_of(r)
        out = R.structured(self.p[k:k + self.n], r.baseline_power_schedule, s,
                           self.b["optimizer"].model.params.max_electrical_power)
        return out + ([] if extra is None else [extra])


def valve_of(r, i, m):
    v = getattr(r, "valve_target_schedule", None)
    return None if not v else list(v)[i:i + m]


def challenger(h, state, k, noseeds, prev=None, last=None):
    r = h.solve(state, k, prev)
    if noseeds:
        return r, r
    shifted = None if last is None else np.r_[last, np.zeros(h.n)][:h.n]
    s = h.solve(state, k, prev, h.seeds(k, r, shifted))
    cands = [r, s]
    p = R.plan_of(min(cands, key=R.value))[0]
    cands.append(h.solve(state, k, prev, R.hops(p, h.p[k:k + h.n], h.b["optimizer"].model.params.max_electrical_power,
                                               h.c["price"]), 1e-9))
    return r, min(cands, key=R.value)


def mask(cell, a):
    h = House(cell, 0, a.plant_error)
    pa, pb = challenger(h, h.b["state"], 0, a.perturb == "noseeds")
    out = {}
    for tag, r in (("prod", pa), ("chal", pb)):
        s, d = R.plan_of(r)
        m = a.replan
        st, money, lo, hi = h.execute(h.b["state"], 0, s[:m], d[:m], valve_of(r, 0, m))
        out[tag] = dict(V0=R.value(r), money=money, V1=R.value(h.solve(st, m, s)), s0=float(s[0]), d0=float(d[0]))
    gap = (out["prod"]["money"] + out["prod"]["V1"]) - (out["chal"]["money"] + out["chal"]["V1"])
    return dict(cell=cell, mode="mask", gap0=out["prod"]["V0"] - out["chal"]["V0"], masked_gap=gap,
                step0_differs=abs(out["prod"]["s0"] - out["chal"]["s0"]) + abs(out["prod"]["d0"] - out["chal"]["d0"]) > 0.05, **out)


def dhw_short(h, st, k):
    """K the executed tank sits under 45 C (the window minimum the grid's house owes) at step k, inside a window."""
    hour = (START.hour + k * R.DT) % 24
    p = h.plant.params
    return max(0.0, p.dhw_min_temp - st.dhw_temperature) if any(a <= hour <= b for a, b in WINDOWS) else 0.0


WINDOWS = ((6.0, 8.5), (17.0, 22.0))  # the hours the planner's requirement reads 45 C on in the grid's house


def loop(cell, a):
    h, res = House(cell, a.days, a.plant_error), {}
    for tag in ("prod", "chal"):
        st, prev, last, S, D = h.b["state"], None, None, [], []
        money = lo = hi = short = 0.0
        tmin = st.dhw_temperature
        for k in range(0, int(a.days * 96), a.replan):
            if a.arm == "dhw" and tag == "chal":
                x = dhwmove.exchange(*h.problem(st, k, prev), "pinned" if a.perturb == "noseeds" else "")
                r = x["r"]
                if "D" in x:
                    r.power_schedule, r.dhw_power_schedule = x["S"], x["D"]
            elif tag == "prod" or a.perturb == "noseeds":
                r = h.solve(st, k, prev)
            else:
                base = h.solve(st, k, prev)
                sh = None if last is None else np.r_[last[a.replan:], np.zeros(a.replan)]
                if a.arm == "hop":
                    q = R.plan_of(base)[0]
                    alt = h.solve(st, k, prev, R.hops(q, h.p[k:k + h.n], h.b["optimizer"].model.params.max_electrical_power, cell)
                                  + ([] if sh is None else [sh]), 1e-9)
                else:
                    alt = h.solve(st, k, prev, h.seeds(k, base, sh))
                r = min((base, alt), key=R.value)
            s, d = R.plan_of(r)
            m = a.replan
            st, c, b_, u = h.execute(st, k, s[:m], d[:m], valve_of(r, 0, m))
            money, lo, hi, prev, last = money + c, lo + b_, hi + u, s, s
            tmin = min(tmin, st.dhw_temperature); short += dhw_short(h, st, k + m)
            S += s[:m].tolist(); D += d[:m].tolist()
        end = h.solve(st, int(a.days * 96), prev, ftol=1e-9)
        togo, breach = float(end.objective_value), R.value(end) - float(end.objective_value)
        on = (np.array(S) + np.array(D)) > 0.05
        res[tag] = dict(money=money, togo=togo, togo_breach=breach, J=money + togo, below=lo, above=hi, dhw_short=short, tank_min=float(tmin), tank_end=float(st.dhw_temperature), kwh=float((np.sum(S) + np.sum(D)) * R.DT),
                        starts=int(np.sum(on[1:] & ~on[:-1]) + on[0]))
    g = res["prod"]["J"] - res["chal"]["J"]
    return dict(cell=cell, mode="loop", arm=a.arm, days=a.days, replan=a.replan, plant_error=a.plant_error, realised_gap=g,
                realised_pct=100 * g / max(abs(res["prod"]["J"]), 1e-9), **res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="mask"); ap.add_argument("--cells", required=True); ap.add_argument("--replan", type=int, default=2)
    ap.add_argument("--days", type=float, default=1); ap.add_argument("--plant-error", type=float, default=1.0)
    ap.add_argument("--shard", default="0/1"); ap.add_argument("--out"); ap.add_argument("--perturb", default="")
    ap.add_argument("--arm", default="seeds", choices=("seeds", "dhw", "hop"))
    a = ap.parse_args()
    t0 = (time.process_time(), time.thread_time())
    cells = open(a.cells[1:]).read().split() if a.cells.startswith("@") else a.cells.split(",")
    i, n = map(int, a.shard.split("/"))
    for c in cells[i::n]:
        try:
            r = (mask if a.mode == "mask" else loop)(c, a)
            key = "masked_gap" if a.mode == "mask" else "realised_gap"
            print(f"RESULT {key}[{c}]={r[key]:.4f} SEK", {k: v for k, v in r.items() if k in ("gap0", "step0_differs", "realised_pct")}, flush=True)
        except Exception as e:  # noqa: BLE001
            r = dict(cell=c, mode=a.mode, error=f"{type(e).__name__}: {e}")
            print("ERROR", c, r["error"], flush=True)
        if a.out:
            with open(a.out, "a") as f:
                f.write(json.dumps(r) + "\n")
    R.footer(t0)


if __name__ == "__main__":
    main()
