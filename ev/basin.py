"""basin.py <root> <out.json> <variant>... : one stress scenario solved by <root>'s own code, a switch changed by hand per variant.

variant   name[,key=value]...   keys:
  cell     scenario fields overriding shoulder/tariff+cycle, as field:value (season, cycling, tariff)
  price    factor on the price series       peak   peak price, SEK/kW      thr   billed peak so far, kW
  tank     tank start, C        buffer  buffer start, C       room  room start, C
  sum      hard   top-k peak sum switches at the tie band, as before #4659; blend  as #4659 has it
  today    off    a day's own billed peak is ignored (#4663)
  seed     a json written by this script, @name of the variant whose space plan becomes one more start
  only     1      the seed is the only start
Prints per variant: evaluations, published objective, the plan's price with each peak sum, its peak part, starts, first difference."""
import json, os, sys
root, out, variants = sys.argv[1], sys.argv[2], sys.argv[3:]
for p in ("custom_components", "tests/hastub", "tests"):
    sys.path.insert(0, os.path.join(root, p))
os.chdir(root)
import numpy as np, stress  # noqa: E402
from heatpump_optimizer import optimizer as om, tariff as tf, runs  # noqa: E402

own = tf._plateau_aware_topk_sum, tf._plateau_aware_topk_sum_batch


def hard(excess, k):
    peak = float(np.max(excess))
    if int(np.sum(excess >= peak - tf._PEAK_TIE_BAND)) > k:
        return tf._smooth_topk_sum(excess, k, tf._PEAK_SMOOTH_TAU)
    return peak if k == 1 else tf._exact_topk_sum(excess, k)


def hard_batch(x, k):
    return np.array([hard(row, k) for row in x])


def blend_of(gap):
    t = min(max((tf._PEAK_TIE_BAND - gap) / (0.5 * tf._PEAK_TIE_BAND), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def blend(excess, k):
    s = np.sort(excess)
    exact = float(s[-1]) if k == 1 else float(np.sum(s[-k:]))
    w = blend_of(float(s[-1]) - float(s[-k - 1])) if s.size > k else 0.0
    return (1.0 - w) * exact + w * tf._smooth_topk_sum(excess, k, tf._PEAK_SMOOTH_TAU) if w else exact


def blend_batch(x, k):
    return np.array([blend(row, k) for row in x])


SUMS = {"own": own, "hard": (hard, hard_batch), "blend": (blend, blend_batch)}


def use(name):
    tf._plateau_aware_topk_sum, tf._plateau_aware_topk_sum_batch = SUMS[name]


got, log, extra = [], [], {}
real_obj, real_pick, real_ms, real_cr = om.HeatPumpOptimizer._solve_objectives, om.HeatPumpOptimizer._warm_start_starts, om._multi_start_minimize, om._commit_runs


def spy(self, h):
    r = real_obj(self, h)
    got.append((self, r[1], h))

    def one(*a, **k):
        sims["one"] += 1
        return r[1](*a, **k)

    def batch(m, *a, **k):
        sims["rows"] += len(m)
        return r[2](m, *a, **k)
    return r[0], one, batch, r[3]


real_run = om._Descents.run
ends = []


def run_one(self, guess):
    r = real_run(self, guess)
    ends.append((round(float(r.fun), 4), np.array(r.x, float), np.array(guess, float)))
    return r


om._Descents.run = run_one


def multi(objective, candidates, bounds, **k):
    cands = list(candidates)
    ends.clear()
    if extra.get("seed") is not None:
        s = np.clip(extra["seed"], [b[0] for b in bounds], [b[1] for b in bounds])
        cands = [s] if extra.get("only") else cands + [s]
    r = real_ms(objective, cands, bounds, **k)
    log.append({"starts": len(cands), "relaxed": round(float(r.fun), 4)})
    return r


def commit(opt, h, scope, relaxed, dhw, maxiter, rescope=None):
    x, sc = real_cr(opt, h, scope, relaxed, dhw, maxiter, rescope)
    log[-1]["committed"] = round(float(sc[1](x, *(() if dhw is None else (dhw,)))), 4)
    log[-1]["relaxed_x"] = np.asarray(relaxed[0], float).tolist()
    if extra.get("each"):  # every descent's end, committed on its own by the same stage
        each = []
        for f, e, _g in list(ends):
            n0 = work[-1].evaluations
            y, sy = real_cr(opt, h, scope, [e], dhw, maxiter, rescope)
            each.append((f, round(float(sy[1](y, *(() if dhw is None else (dhw,)))), 4), work[-1].evaluations - n0))
        log[-1]["each"] = sorted(each)
    log[-1]["dhw_steps"] = [] if dhw is None else np.flatnonzero(dhw > 0.1).tolist()
    return x, sc


work, arms = [], []
# plans priced one by one, and rows of a batch
sims = {"one": 0, "rows": 0}
real_enter, real_better = stress.SolverWork.__enter__, om._better_objective


def enter(self):
    work.append(self)
    return real_enter(self)


def better(left, right):  # the last pair _lowest_arm ranks is (descended, all-off)
    arms.append((float(left.objective_value) + left.dhw_breach_cost, float(right.objective_value) + right.dhw_breach_cost))
    return real_better(left, right)


stress.SolverWork.__enter__, om._better_objective = enter, better
om.HeatPumpOptimizer._solve_objectives, om._multi_start_minimize, om._commit_runs = spy, multi, commit
rows = {}
for v in variants:
    name, *keys = v.split(",")
    kw = dict(x.split("=", 1) for x in keys)
    use(kw.get("sum", "own"))
    if kw.get("today") == "off" and hasattr(tf, "_window_thresholds"):
        tf._window_thresholds = lambda bill, n: bill.threshold_kw
    combo = dict(season="shoulder", two_zone=True, dhw=True, tariff=True, pv=False, cycling=1.0)
    for f in filter(None, kw.get("cell", "").split("+")):
        a, b = f.split(":")
        combo[a] = b if a == "season" else float(b) if a == "cycling" else b == "1"
    state = {k: float(kw[a]) for a, k in (("tank", "dhw_temperature"), ("buffer", "buffer_tank_temperature")) if a in kw}
    if "room" in kw:
        state.update({k: float(kw["room"]) for k in ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")})
    real_prices, real_cfg = stress.prices, stress.OptimizationConfig
    stress.prices = lambda *a, f=float(kw.get("price", 1.0)): np.asarray(real_prices(*a), dtype=float) * f

    class Cfg(real_cfg):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            if "clamp" in kw:  # an install that cannot duty-cycle
                self.clamp_planned_levels = True

        def __setattr__(self, k, val):
            if k == "peak_price_per_kw" and "peak" in kw and val == 20.0:
                val = float(kw["peak"])
            if k == "peak_threshold_kw" and "thr" in kw and val == 3.0:
                val = float(kw["thr"])
            super().__setattr__(k, val)
    stress.OptimizationConfig = Cfg if {"peak", "thr", "clamp"} & set(kw) else real_cfg
    extra.clear()
    extra["each"] = kw.get("each")
    if "seed" in kw:  # file@variant is its published space plan, file@variant@relaxed its last solve's relaxed one
        f, n, *part = kw["seed"].split("@")
        o = (rows if f == "here" else json.load(open(f)))[n]
        extra.update(seed=np.array(o["log"][-1]["relaxed_x"] if part else o["s"]), only=kw.get("only"))
    got.clear(), log.clear(), arms.clear(), sims.update(one=0, rows=0)
    try:
        run = stress.build_case(**combo, state=state or None)
    finally:
        stress.prices, stress.OptimizationConfig = real_prices, real_cfg
    r, (opt, objective, h), counted = run["result"], got[-1], dict(sims)
    s, d = np.array(r.power_schedule, float), np.array(r.dhw_power_schedule or [0.0] * len(r.power_schedule), float)
    price = {}
    for n in ("hard", "blend"):
        use(n)
        price[n] = round(float(objective(s, d, None, getattr(opt, "_space_avail", None))), 5)
        price[n + "_peak"] = round(float(opt._grid_terms(h.n_steps, h.dt, h.start_time)[0](s + d, None)), 5)
    others = {}
    for k in filter(None, kw.get("vs", "").split("+")):
        f, n = k.split("@")
        o = (rows if f == "here" else json.load(open(f)))[n]
        use("blend")
        others[n] = round(float(objective(np.array(o["s"]), np.array(o["d"]), None, getattr(opt, "_space_avail", None))), 5)
    use("own")
    rows[name] = {"evals": int(run["solver_evals"]) - sum(e[2] for x in log for e in x.get("each", ())), "sims": counted, "arms": [[round(q, 4) for q in w] for w in arms], "published": round(float(r.objective_value), 5), **price, "vs": others,
                  "starts": int(runs.start_count(s + d, opt.model.params.min_electrical_power, h.compressor_running)),
                  "log": list(log), "s": s.tolist(), "d": d.tolist()}
    print(name, {k: x for k, x in rows[name].items() if k not in "sd" and k != "log"}, flush=True)
    for x in log:
        print("     ", {k: y for k, y in x.items() if k != "relaxed_x"}, flush=True)
    json.dump(rows, open(out, "w"))
