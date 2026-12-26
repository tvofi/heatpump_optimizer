"""The tank stop of the space pump (R12-OWNER-CIRCULATION-PLANNING), in a closed loop over the D12 rows it reaches.

Every row whose install has a store behind a valve; where ``pump_schedule.tank_between`` or a
thermometer the install lacks refuses the stop, ``stop`` is ``today``. A play: a day under
today's pump settles the house, the store is then set to the pair's temperature, and the
count begins. A solve every STEP_H hours, the product's default (``--step 2``: the form's
longest), from the plant's own state; the pump minute by minute through the product's own
``space_pump_should_run`` and ``tank_stop``, in a plant that has no ThermalModel. One number
judges a row: the bill, plus the comfort terms with the product's own weights, the end heat at
what it costs to make again. Missed hot water, time under the minimum and the peak stand alone.

    python3 dev/audit/harnesses/r12_circulation_tank_stop.py play ROWS K/N OUT [options]
    python3 dev/audit/harnesses/r12_circulation_tank_stop.py judge OUT...
    python3 dev/audit/harnesses/r12_circulation_tank_stop.py list OUT...   (the cases over the limit, for --only)
    python3 dev/audit/harnesses/r12_circulation_tank_stop.py settings ROWS   (each setting of the rows, and whether the product reads it)

ROWS is d12_no_worse/rows.json at 80b110546be2e613db59dfa0233fe80ed6cfb04c. Run it
from the repository root, one process per K.
Rules: ``today``; ``stop``, the product's, its plan told where the water stands, and the
pump standing only where that plan is the lower; ``simple``, the stop where the
product's rules allow it, whatever the plan finds, and a plan that is not told; ``part1``, that without the wood-tank rule; ``null``, today on a price moved by a
millionth; planted, each worse somewhere: ``early`` (0.2 K under the top),
``first`` (back at the hour's target for the warmest zone, any hot tank ends
it), ``off`` (stands all day). The plant's hot-water tank refills through the wood tank's
coil where the install has one; ``--no-coil`` plays it without, as the first runs were. ``rule@v`` solves on draw ``v`` of that millionth.
"""
import argparse, collections, dataclasses, json, math, os, sys, warnings
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]; warnings.simplefilter("ignore")
from datetime import datetime, timedelta
import numpy as np
from types import SimpleNamespace
from profiles import solve_inputs, prices, weather
from heatpump_optimizer import away, const, pump_schedule as PS, valve_store
from heatpump_optimizer import optimizer as O, thermal_model as TM
from heatpump_optimizer.thermal_model import channel_heating_steps
START, DT = datetime(2026, 1, 15), 0.25
STEP_H = const.DEFAULT_OPTIMIZATION_INTERVAL / 60                 # the product's own; the form's longest is LONGEST_H
LONGEST_H = 2.0
SEEN = []
real = O.HeatPumpOptimizer._comfort_terms_batch                    # the product's own series, as its solve hands them over
def noted(self, *a, **k): SEEN[:] = [a[3:] + tuple(k.values())]; return real(self, *a, **k)
O.HeatPumpOptimizer._comfort_terms_batch = noted
MEMO = {}


def solved(p, cfg, name, i, kw, planned=None):
    """One solve; the rules of a pair start from the same state, so the first is made once."""
    key = (name, i, repr(kw["initial_state"]), repr(planned))
    if key not in MEMO:
        if next(iter(MEMO), key)[0] != name: MEMO.clear()                  # one pair's solves are kept, the settling day's among them
        opt = O.HeatPumpOptimizer(TM.ThermalModel(p), cfg); r = opt.optimize(inputs=dataclasses.replace(solve_inputs(**kw), planned_stop=planned)); MEMO[key] = (opt, r, SEEN[0])
    return MEMO[key]


class Plant:
    """Stores of two nodes, a valve, one or two rooms, a slab. Parameters up to 15 % off the planner's."""
    def __init__(s, c, p, four_way, real_emitters, seed, tank, coil=True):
        r = np.random.default_rng(seed); j = lambda x: float(x) * (1 + r.uniform(-0.15, 0.15))
        s.p, s.four, s.two = p, four_way, bool(p.two_zone_enabled); n = s.n = 2 if s.two else 1
        s.wood_on = bool(c.get("wood_furnace_enabled") or p.wood_tank_configured); s.combi = bool(p.combi_tank_active)
        s.has_dhw, s.direct = bool(p.dhw_enabled), bool(p.slab_fed_direct)
        if s.two: s.ua_out, s.c_air = [j(p.upper_floor_heat_loss), j(p.lower_floor_heat_loss)], [j(p.upper_floor_thermal_mass), j(p.lower_floor_thermal_mass)]
        else: s.ua_out, s.c_air = [j(p.heat_loss_coefficient)], [j(p.room_thermal_mass)]
        ua = valve_store.two_zone_uas(p) if s.two else (0.0, valve_store.valve_ua(p))
        loss = sum(s.ua_out)
        if real_emitters: ua = (s.ua_out[0] * 36 / 34 * 1.2, s.ua_out[1] * 36 / 14 * 1.2) if s.two else (0.0, loss * 36 / 14 * 1.2)
        s.ua, s.k_slab, s.c_slab, s.k_z = [j(u) for u in ua], j(p.slab_heat_transfer), j(p.slab_thermal_mass), 0.25
        s.mcp = max(0.2, loss * 36 / 8)                               # circuit water, kW/K
        vol = [p.buffer_tank_volume] + ([p.wood_tank_volume] if p.wood_tank_configured else [])
        s.c = [v * 1.163e-3 / 2 for v in vol]; s.S = [[tank, tank - 5.0] for _ in vol]
        s.T, s.slab, s.dhw = [21.0] * n, 22.0, 50.0
        s.c_dhw = max(p.dhw_tank_volume, 50.0) * 1.163e-3; s.area = float(c.get("window_area", 18.0)); s.missed = 0.0; s.top_max = float(p.buffer_max_temp)
        s.coil = min(1.0, j(TM.DHW_WOOD_COIL_EFFECTIVENESS)) if coil and p.dhw_coil_active else 0.0   # drawn last: the other parameters stay as they were
    def cop(s, out, t): return float(np.clip(3.4 + 0.05 * out - 0.03 * (t - 40), 1.6, 5.5))
    def step(s, on, q_el, q_dhw, out, so, hour, set_t, dt):
        """One minute. set_t: the valve's indoor target."""
        top = max(x[0] for x in s.S); hot = int(np.argmax([x[0] for x in s.S])); q = [0.0, 0.0]
        warm = max(s.T); ask = warm + 12 * (set_t - warm) + 2.0
        if on:
            low = float(np.mean([x[1] for x in s.S])); flow = min(top, ask); node = 0
            if s.four and low > flow: flow, node = low, 1             # above its set point the 4-way valve gives the stores' bottoms
            zone = [s.T[0], s.slab]
            q = [s.ua[0] * max(0.0, flow - zone[0]) if s.two else 0.0, s.ua[1] * max(0.0, (top if s.direct else flow) - zone[1])]
            cap = s.mcp * max(0.0, flow - min(zone)) * 0.9 if not s.direct else 1e9; tot = sum(q)
            if tot > cap > 0: q = [x * cap / tot for x in q]; tot = cap
            if tot > 1e-9:
                ret = max(flow - tot / s.mcp, min(zone))
                if node == 0:
                    x, c = s.S[hot], s.c[hot]; m = min(tot / max(x[0] - ret, 1.0), 0.8 * c / dt)
                    got = m * (x[0] - ret); x[0], x[1] = x[0] + m * (x[1] - x[0]) * dt / c, x[1] + m * (ret - x[1]) * dt / c
                    q = [y * got / tot for y in q]
                else:
                    if s.direct: s.S[hot][0] -= q[1] * dt / s.c[hot]; tot = q[0]   # the direct slab's water leaves the hot top
                    back = flow - tot / s.mcp                          # an equal flow through each bottom: a cold bottom is warmed by it, never drawn on
                    for x, c in zip(s.S, s.c): x[1] += s.mcp / len(s.S) * (back - x[1]) * dt / c
        heat = q_el * s.cop(out, s.S[0][1]); s.S[0][1] += heat * dt / s.c[0]
        if s.wood_on and 17 <= hour < 21: s.S[-1][1] += 7.0 * dt / s.c[-1]          # a fire the plan does not know
        draw = 2.2 if (6 <= hour < 8.5 or 17 <= hour < 19) and s.has_dhw else 0.0    # hot water, about 10 kWh a day
        if s.combi and draw:
            t = max(x[0] for x in s.S); s.missed += dt * (t < 45.0); i = int(np.argmax([x[0] for x in s.S])); s.S[i][1] -= draw * dt / s.c[i]
        elif s.has_dhw:
            s.missed += dt * bool(draw and s.dhw < 43.0)
            if s.coil and draw:                                       # mains water at 10 warmed on its way through the wood tank
                w = s.S[-1]; got = draw * min(1.0, s.coil * max(0.0, sum(w) / 2 - 10.0) / 45.0)
                w[0] -= got / 2 * dt / s.c[-1]; w[1] -= got / 2 * dt / s.c[-1]; draw -= got
            s.dhw += (q_dhw * s.cop(out, s.dhw) - draw - 0.002 * (s.dhw - 20)) * dt / s.c_dhw
        for x, c in zip(s.S, s.c):
            x[0] -= 0.0015 * (x[0] - 18) * dt / c; x[1] -= 0.0015 * (x[1] - 18) * dt / c
            if x[1] > x[0]: x[0] = x[1] = sum(x) / 2
            x[0], x[1] = min(x[0], 95.0), min(x[1], 95.0)
        q_s = s.k_slab * (s.slab - s.T[-1]); s.slab += (q[1] - q_s) * dt / s.c_slab
        T = list(s.T)
        for z in range(s.n):
            g = (q[0] if z == 0 and s.two else 0) + (q_s if z == s.n - 1 else 0) + (0.3 + so * s.area * 2.5e-4) / s.n + (s.k_z * (T[1 - z] - T[z]) if s.two else 0)
            s.T[z] += (g - s.ua_out[z] * (T[z] - out)) * dt / s.c_air[z]
        return heat
    def held(s):
        return sum(c * sum(x) for x, c in zip(s.S, s.c)) + s.c_slab * s.slab + sum(c * t for c, t in zip(s.c_air, s.T)) + (s.c_dhw * s.dhw if s.has_dhw and not s.combi else 0.0)

def measured(s, out):
    b = float(np.mean(s.S[0]))
    return TM.ThermalState(room_temperature=float(np.mean(s.T)), slab_temperature=s.slab, outdoor_temperature=float(out), dhw_temperature=s.S[0][0] if s.combi else s.dhw,
                           dhw_hours_since_legionella=20.0, upper_floor_temperature=s.T[0], lower_floor_temperature=s.T[-1], buffer_tank_temperature=b,
                           wood_tank_temperature=float(np.mean(s.S[1])) if len(s.S) > 1 else None)


class Stopper:
    """One rule's stop, on the product's ``tank_stop`` or a planted form of it."""
    def __init__(s, rule, p, c): s.rule, s.stop, s.held, s.since, s.p, s.c = rule, PS.TankStop(), False, 99, p, c; s.ours = PS.tank_between(p, c)
    def fired(s, plant):
        """The product's own reading of the store a fire warms: None where the install names no thermometer for it."""
        return PS.fired_store_c(s.p, s.c, SimpleNamespace(live=lambda key: plant.S[-1][0] if s.c.get(key) else None), False)
    def told(s, p, plant):
        """``SolveInputs.planned_stop`` as the product hands it over: only its own rule tells the plan."""
        if s.rule != "stop" or not s.ours or s.fired(plant) is None: return None
        zones = ("upper", "lower") if plant.two else ("room",)
        fired = PS.PlannedStop.fired_store(p) if plant.wood_on else None
        return PS.PlannedStop(s.stop, zones, fired, -math.inf, plant.top_max)
    def holds(s, plant, out, lo, hi, hour_goal, goal, now, pays):
        if s.rule in ("today", "null") or s.rule in ("stop", "simple") and not s.ours: return False
        if s.rule == "off": return out >= 0
        if s.rule == "first":
            s.since += 1; hot = max(x[0] for x in plant.S) > plant.top_max - 3; ends = out < 0 or min(plant.T) < lo + 0.3 or hot
            h = not ends and (max(plant.T) > hour_goal if s.held else max(plant.T) >= hi - 0.2)
            if h != s.held and (s.since >= 30 or ends): s.held, s.since = h, 0
            return s.held
        house = PS.TankHouse(True, [(t, lo) for t in plant.T], hi - (0.2 if s.rule == "early" else 0.0), goal, out,
                             s.fired(plant), plant.top_max, pays)
        s.stop = PS.tank_stop(house, s.stop, now); return s.stop.holds


def play(name, w, rule, four_way, real_em, seed, tank, extra=(), hours=24, step_h=STEP_H, exercise=True, coil=True, settle=24):
    c = dict(w["config"], **dict(extra)); p = TM.ThermalParameters.from_config(c); i0 = int(settle / DT); n = i0 + int(hours / DT)
    cfg = O.OptimizationConfig.from_mapping(c); size = n + 96         # the coordinator's own two calls (``_build_params``)
    assert (cfg.horizon_hours, cfg.time_step_minutes, i0 % 96) == (24, 15, 0)
    if not exercise: PS.STAND_MAX_S = math.inf
    wx = [np.resize(np.asarray(x, float)[:96], size) for x in weather(w["climate"], START)]; px = np.resize(np.asarray(prices(w["price"], START), float)[:96], size)
    full = rule; rule, _, v = rule.partition("@"); v = 7 if rule == "null" else int(v or 0)
    asked = px * (1 + 1e-6 * np.random.default_rng(v).uniform(-1, 1, size)) if v else px; name = (name, v, tank, four_way)
    s = Plant(c, p, four_way, real_em, seed, tank, coil); held0 = s.held(); starts, still, trace, bill, hp, was = 0, 0.0, [], 0.0, 0, False
    on, set_t, peak, under, cold, first, stopper, stand, longest = True, p.mixing_valve_target or p.comfort_ceiling, 0.0, 0.0, 0.0, None, Stopper(rule, p, c), 0, 0
    for i in range(n):
        if i == i0:                                                   # the house has settled under today's pump: the store at the pair's temperature, and every count from here
            s.S = [[tank, tank - 5.0] for _ in s.S]; s.missed, held0, first, begun = 0.0, s.held(), None, list(s.T)
            starts, still, trace, bill, hp, peak, under, cold, stand, longest = 0, 0.0, [], 0.0, 0, 0.0, 0.0, 0.0, 0, 0
        k = i % round(LONGEST_H / DT) if i < i0 else (i - i0) % round(step_h / DT); now = START + timedelta(minutes=15 * i)
        if k == 0:
            f = [x[i:i + 96] for x in wx]; kw = dict(initial_state=measured(s, wx[0][i]), prices=asked[i:i + 96], outdoor_temps=f[0], wind_speeds=f[1], precipitation=f[2], solar_radiation=f[3], start_time=now)
            opt, r, h = solved(p, cfg, name, i, kw, stopper.told(p, s) if i >= i0 else None)
            if first is None: first = (opt, [np.resize(np.asarray(x, float), n) for x in h[:4]])
            sp = np.array(r.power_schedule); hw = np.array(r.dhw_power_schedule) if len(r.dhw_power_schedule or ()) else np.zeros(96)
            heats, curve = channel_heating_steps(list(sp), list(hw)), np.array(r.displace_schedule)
            vt = r.valve_target_schedule if len(r.valve_target_schedule or ()) else None
        q_el, q_d = (sp[k] + hw[k], 0.0) if s.combi else (sp[k], hw[k])
        if s.S[0][1] > s.top_max: q_el = 0.0                          # the heat pump's own thermostat
        lo, out = float(first[1][1][i]), float(wx[0][i]); hi, goal = away.delivered_band(cfg, None, now, frozenset()); hour_goal = float(first[1][0][i])
        hp += int(q_el + q_d > .05 and not was); was = q_el + q_d > .05
        for m in range(15):
            a = PS.space_pump_should_run(plan_heat_now=bool(heats[k]), plan_heat_next=bool(heats[min(k + 1, 95)]), curve_driven=was or abs(curve[k]) > 0.01, rails=[(t, lo) for t in s.T], outdoor_temp=out)[0]
            want = a and not (i >= i0 and stopper.holds(s, out, lo, hi, hour_goal, goal, now + timedelta(minutes=m), rule != "stop" or r.pump_stands))
            starts += int(want and not on); on = want; stand = 0 if on else stand + 1; longest = max(longest, stand)
            s.step(on, q_el, q_d, out, float(wx[3][i]), i / 4 % 24 + m / 60, float(vt[k]) if vt is not None else set_t, 1 / 60); still += (not on) / 60
        bill += DT * (q_el + q_d) * px[i]; trace.append(list(s.T)); peak = max(peak, max(s.T) - hi); under += DT * (min(s.T) < lo - 0.05); cold += DT * max(0.0, lo - min(s.T))
    opt, h = first; z = np.array([begun] + trace).T[:, None, :]
    days = [z[:, :, d * 96:d * 96 + 97] for d in range((n - i0) // 96)]      # the product's terms are a day's: summed over the days played
    pens = [opt._comfort_terms_batch(y.mean(axis=0), y[0], y[-1], *[x[:96] for x in h]) for y in days]
    unit = (float(np.percentile(px, 25)) / 4 + float(px.mean()) / 3) / 2; gain = s.held() - held0
    limits, pull = sum(float(q[0][0]) for q in pens), sum(float(q[1][0]) for q in pens)
    return dict(step=step_h, rule=full, four=four_way, real=real_em, tank=tank, bill=bill, end=-unit * gain, limits=limits, pull=pull, number=bill - unit * gain + limits + pull,
                missed=s.missed, under=under, cold=cold, peak=peak, starts=starts, still=still, longest=longest / 60, hp=hp, kept=max(x[0] for x in s.S))


def cases(rows, fire=False):
    """Every row with a store behind a valve, those the stop leaves as today among them; ``fire``: the rows without a fire, given one into the buffer."""
    for kind, name, w in rows:
        if not isinstance(w, dict): continue
        p = TM.ThermalParameters.from_config(w["config"])
        store = p.buffer_is_store and "buffer_tank_volume" in w["config"] and not p.combi_tank_active and not p.nzone_active
        if store and not (fire and (p.wood_tank_configured or w["config"].get("wood_furnace_enabled"))): yield f"{kind} {name}", w


def run(a):
    (k, n), rules = map(int, a.part.split("/")), a.rules.split(","); extra = [("ecl110_displace_min", a.dmin)] if a.dmin is not None else []
    extra += [("wood_furnace_enabled", True), ("buffer_tank_temp_entity", "sensor.b")] if a.fire else []
    extra += [(k, v) for k, _, v in (x.partition("=") for x in a.set)]
    only = {tuple(x) for x in json.load(open(a.only))} if a.only else None
    todo = [(q, row, w, tank, four) for q, (row, w) in enumerate(cases(json.load(open(a.rows)), a.fire)) if q % a.every == 0 and row.startswith(a.row) and w["climate"].startswith(tuple(a.climate.split(",")))
            for tank in (float(t) for t in a.tanks.split(",")) for four in (False, True) if only is None or (row, tank, four) in only]
    with open(a.out, "w") as out:
        for q, row, w, tank, four in todo[k::n]:
            for rule in rules:
                try: got = play(row, w, rule, four, (q + four) % 2 == 0 and not a.plan_emitters, a.seed or 1 + four, tank, extra, a.hours, a.step, not a.no_exercise, not a.no_coil, a.settle)
                except Exception as e: got = dict(rule=rule, four=four, tank=tank, error=f"{type(e).__name__}: {e}"[:200])
                out.write(json.dumps(dict(row=row, climate=w["climate"], seed=a.seed, **got)) + "\n"); out.flush()


def settings(path):
    """Every key the rows set, read by one of the product's own parses or not: another value in its place moves one, whether or not the row's is the default."""
    from heatpump_optimizer.entry_config import EntryConfig
    seen = collections.defaultdict(collections.Counter); parses = (TM.ThermalParameters.from_config, O.OptimizationConfig.from_mapping, EntryConfig.from_mapping)
    def moves(c, key):
        v = c[key]; others = [not v] if isinstance(v, bool) else [v * 1.03 + 0.1, v * 0.97 - 0.1] if isinstance(v, (int, float)) else [None, f"{v}x"] if isinstance(v, str) else [None]
        whole = [repr(f(c)) for f in parses]
        for x in others + ["absent"]:
            try: got = [repr(f({**{k: q for k, q in c.items() if k != key}, **({} if x == "absent" else {key: x})})) for f in parses]
            except Exception: return True
            if got != whole: return True
        return False
    for _row, w in cases(json.load(open(path))):
        for key in w["config"]: seen[key]["read" if moves(w["config"], key) else "unread"] += 1
    for key, got in sorted(seen.items(), key=lambda x: (x[1]["read"] > 0, x[0])): print(f"{key:44s}", dict(got))
    print("RESULT keys", len(seen), "read", sum(x["read"] > 0 for x in seen.values()), "never", sum(not x["read"] for x in seen.values()))


def read(files):
    pairs, errors = collections.defaultdict(dict), []
    for f in files:
        for l in open(f):
            d = json.loads(l)
            if "error" in d: errors.append(d); continue
            rule, _, v = d["rule"].partition("@"); pairs[d["row"], d["tank"], d["four"], v, d["seed"] or 0, d["step"]][rule] = d
    return pairs, errors


def verdict(a, b):
    """``b`` against ``a``, one pair: the number, then what money never buys."""
    g, tol = b["number"] - a["number"], max(0.02, 0.001 * abs(a["number"]))
    hard = [n for n, bad in (("more hot water missed", b["missed"] > a["missed"] + 0.05), ("longer under the minimum", b["under"] > a["under"] + 1e-9),
                             ("peak higher by over 0.05 K", b["peak"] > a["peak"] + 0.05)) if bad]
    return "worse" if g > tol else "better" if g < -tol else "same", g, hard


def judge(files):
    pairs, errors = read(files); print("errors", len(errors), errors[:1])
    for rule in ("null", "stop", "simple", "part1", "early", "first", "off"):
        got = {k: verdict(v["today"], v[rule]) for k, v in pairs.items() if rule in v and "today" in v}
        if not got: continue
        c = collections.Counter(w for w, _g, _h in got.values()); c.update(h for _w, _g, hard in got.values() for h in hard)
        acts = sum(pairs[k][rule]["still"] > pairs[k]["today"]["still"] + 0.01 for k in got)
        print(rule, "pairs", len(got), "rows", len({k[0] for k in got}), "acts", acts, dict(c), "largest rise", f"{max(g for _w, g, _h in got.values()):.3f}",
              "pump starts, most", max(pairs[k][rule]["starts"] for k in got), "heat pump starts more", sum(pairs[k][rule]["hp"] - pairs[k]["today"]["hp"] for k in got))
        for k, (w, g, hard) in sorted(got.items()):
            if w == "worse" or hard: print(f"  {rule} {w} {hard or ''}: {k[0][:80]} tank {k[1]:.0f} {'4' if k[2] else '3'}-way @{k[3]} seed {k[4]} every {k[5]:g} h: {g:+.3f} on {pairs[k]['today']['number']:.3f}")


def listed(files):
    pairs, _errors = read(files)
    print(json.dumps(sorted({k[:3] for k, v in pairs.items() if "stop" in v and (verdict(v["today"], v["stop"])[0] == "worse" or verdict(v["today"], v["stop"])[2])})))


if __name__ == "__main__":
    P = argparse.ArgumentParser(description="the tank stop over the D12 rows"); sub = P.add_subparsers(dest="do", required=True); q = sub.add_parser("play")
    for x in ("rows", "part", "out"): q.add_argument(x)
    q.add_argument("--rules", default="today,stop"); q.add_argument("--tanks", default="50,65"); q.add_argument("--every", type=int, default=1); q.add_argument("--row", default="")
    q.add_argument("--climate", default="", help="prefixes, by comma"); q.add_argument("--set", action="append", default=[], help="KEY=VALUE, one more setting of the install")
    q.add_argument("--dmin", type=float); q.add_argument("--fire", action="store_true"); q.add_argument("--only"); q.add_argument("--hours", type=int, default=48); q.add_argument("--settle", type=int, default=24, help="hours under today's pump before the count, whole days")
    q.add_argument("--step", type=float, default=STEP_H, choices=(STEP_H, 1.0, LONGEST_H), help="hours between two solves, one the form allows"); q.add_argument("--seed", type=int, help="the plant's draw; without it 1 behind the 3-way valve and 2 behind the 4-way"); q.add_argument("--no-exercise", action="store_true"); q.add_argument("--no-coil", action="store_true"); q.add_argument("--plan-emitters", action="store_true")
    for x in ("judge", "list", "settings"): sub.add_parser(x).add_argument("files", nargs="+")
    A = P.parse_args(); run(A) if A.do == "play" else judge(A.files) if A.do == "judge" else settings(A.files[0]) if A.do == "settings" else listed(A.files)
