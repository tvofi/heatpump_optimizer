"""Closed loop over the D12 rows that have a tank between: a new solve every STEP_H hours from the plant's own state,
the pump played minute by minute in a plant that has no ThermalModel. Every row is judged by the one number:
bill plus the product's own comfort terms, end heat at what it costs to make again; missed hot water stands alone.
python3 proto/loop.py ROWS K/N OUT [RULES] [START] : ROWS is d12_no_worse/rows.json at 80b11054, run from the repository root.
Round 4: "today" is the product's own rule on the product's own curve value; "part1" is today's answer and the new stop, combi stores as today.
Round 5: "part1" begins at the top; "early" is round 4's form, 0.2 K under it, and is what part1.out was made with.
DMIN=0 sets the lower end of the curve range on every row; PART1=1 plays only the rows Part 1 changes (no combi store);
ALTERNATE=1 gives each row one of the two start temperatures in turn."""
import sys, json, time, warnings, os
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]; warnings.simplefilter("ignore")
from datetime import datetime, timedelta
import numpy as np
from profiles import solve_inputs, prices, weather
from heatpump_optimizer import mixing_valve, valve_store
from heatpump_optimizer import optimizer as O, thermal_model as TM
from heatpump_optimizer.thermal_model import channel_heating_steps
from heatpump_optimizer.pump_schedule import space_pump_should_run
START, DT, N, STEP_H = datetime(2026, 1, 15), 0.25, 96, 6
SEEN = []
real = O.HeatPumpOptimizer._comfort_terms_batch                    # the product's own series, as its solve hands them over
def noted(self, *a, **k): SEEN[:] = [a[3:] + tuple(k.values())]; return real(self, *a, **k)
O.HeatPumpOptimizer._comfort_terms_batch = noted
MEMO = {}
def solved(p, cfg, name, i, kw, targets=None):
    """One solve; the rules of a pair start from the same state, so the first is made once."""
    key = (name, i, repr(kw["initial_state"]), None if targets is None else targets.tobytes())
    if key not in MEMO:
        if len(MEMO) > 60: MEMO.clear()
        opt = O.HeatPumpOptimizer(TM.ThermalModel(p), cfg); hold = O.HeatPumpOptimizer._derive_hold_schedule
        if targets is not None:
            O._Horizon = lambda **q: realH(**{**q, "valve_targets": targets}); O.HeatPumpOptimizer._derive_hold_schedule = lambda *a: None
        try: r = opt.optimize(inputs=solve_inputs(**kw))
        finally: O._Horizon, O.HeatPumpOptimizer._derive_hold_schedule = realH, hold
        MEMO[key] = (opt, r, SEEN[0])
    return MEMO[key]
realH = O._Horizon

def why_not(c):
    """The gate of section 4: '' when a tank is proven to stand between, else the reason the row stays as today."""
    p = TM.ThermalParameters.from_config(c)
    if not mixing_valve.is_throttling(p.mixing_valve_mode): return "no throttling valve"
    if "buffer_tank_volume" not in c: return "volume not entered"
    return "" if p.buffer_is_store else "under 100 L"

class Plant:
    """Stores of two nodes, a valve, one or two rooms, a slab. Parameters up to 15 % off the planner's."""
    def __init__(s, c, p, four_way, real_emitters, seed, tank):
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
            s.missed += dt * bool(draw and s.dhw < 43.0); s.dhw += (q_dhw * s.cop(out, s.dhw) - draw - 0.002 * (s.dhw - 20)) * dt / s.c_dhw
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

def no_way_out(s):
    """The tank line: a store a fire heats is within 3 K of its maximum. The heat pump stops itself, so its own tank needs no way out.
    TANKLINE=any is the line as first tried, for every store."""
    x = max(y[0] for y in s.S) if os.environ.get("TANKLINE") == "any" else s.S[-1][0] if s.wood_on else 0.0
    return x > s.top_max - 3

def new_stop(s, held, out, lo, hi, goal, early=0.0):
    """Part 1: whether the one new stop holds the pump. held: it held it at the last step. It never starts a pump, it only stops one.
    It begins at the top; early=0.2 is the form of round 4 (rule "early"), which began 0.2 K under it."""
    if out < 0 or min(s.T) < lo + 0.3 or no_way_out(s): return False
    return min(s.T) > goal and (held or max(s.T) >= hi - early)        # no room under its target, and one at its top

def rails(rule, s, heat, nxt, out, lo, hi, was, goal):
    """Whether the pump runs, for the rules of round 2. 'always' is their "today": with the default curve range the product never stops."""
    if rule == "off": return out < 0                                   # planted: a pump that stands all day must come out worse
    if rule == "always" or out < 0 or min(s.T) < lo + 0.3: return True
    if max(x[0] for x in s.S) > s.top_max - 3: return True
    top = max(s.T) >= hi - (0.2 if was else 0.5)                     # the live stop at the top of the band, 0.3 K to come back
    if rule == "hold": return not (max(s.T) >= hi - 0.2 if was else max(s.T) > goal)   # stopped at the top, back only at the target
    if rule == "stop": return not top
    run, _ = space_pump_should_run(plan_heat_now=heat, plan_heat_next=nxt, curve_driven=False, zone_temps=s.T, floor_temp=lo, outdoor_temp=out)
    return run and not top

def told(opt, p, st, power, wx, lo, n):
    """The plan walked under today's other rails: the valve targets a second solve is given."""
    on_t = p.mixing_valve_target or p.comfort_ceiling; tg, s = [], st
    for i in range(n):
        T = [s.upper_floor_temperature, s.lower_floor_temperature] if p.two_zone_enabled else [s.room_temperature]
        run, _ = space_pump_should_run(plan_heat_now=power[i] > .05, plan_heat_next=power[min(i + 1, n - 1)] > .05, curve_driven=False, zone_temps=T, floor_temp=float(lo[i]), outdoor_temp=float(wx[0][i]))
        tg.append(on_t if run else -60.0)
        s = opt.model.simulate_step(s, power[i], wx[0][i], wx[1][i], wx[2][i], wx[3][i], dt_hours=DT, valve_target=tg[-1])
    return np.array(tg)

def play(name, w, rule, four_way, real_em, seed, tank):
    c = dict(w["config"], **({"ecl110_displace_min": float(os.environ["DMIN"])} if "DMIN" in os.environ else {})); p = TM.ThermalParameters.from_config(c)
    import dataclasses
    cfg = dataclasses.replace(O.OptimizationConfig.from_mapping(c), horizon_hours=24, time_step_minutes=15)
    wx = [np.resize(np.asarray(x, float)[:96], 192) for x in weather(w["climate"], START)]; px = np.resize(np.asarray(prices(w["price"], START), float)[:96], 192)
    full = rule; rule, _, v = rule.partition("@"); v = 7 if rule == "null" else int(v or 0)   # rule@v: prices off by a millionth, draw v
    asked = px * (1 + 1e-6 * np.random.default_rng(v).uniform(-1, 1, 192)) if v else px; name = (name, v)
    s = Plant(c, p, four_way, real_em, seed, tank); held0 = s.held(); on, age, starts, still, trace, bill, hp, was = True, 99, 0, 0.0, [], 0.0, 0, False
    set_t = p.mixing_valve_target or p.comfort_ceiling; solves, peak = 0, 0.0; under = cold = 0.0; first = None; held, since, idle = False, 99, 0.0
    for i in range(N):
        k = i % (STEP_H * 4)
        if k == 0:
            now = START + timedelta(minutes=15 * i); st = measured(s, wx[0][i])
            f = [x[i:i + 96] for x in wx]; kw = dict(initial_state=st, prices=asked[i:i + 96], outdoor_temps=f[0], wind_speeds=f[1], precipitation=f[2], solar_radiation=f[3], start_time=now)
            opt, r, h = solved(p, cfg, name, i, kw); solves += 1; targets, lows, highs, band = h[:4]
            if first is None: first = (opt, h)
            if rule == "told":
                tg = told(opt, p, measured(s, wx[0][i]), np.array(r.power_schedule), f, lows, 96); r = solved(p, cfg, name, i, kw, tg)[1]; solves += 1
            sp = np.array(r.power_schedule); hw = np.array(r.dhw_power_schedule) if len(r.dhw_power_schedule or ()) else np.zeros(96)
            heats, curve = channel_heating_steps(list(sp), list(hw)), np.array(r.displace_schedule)
            vt = r.valve_target_schedule if rule != "told" and len(r.valve_target_schedule or ()) else None
        if s.combi: q_el, q_d = sp[k] + hw[k], 0.0
        else: q_el, q_d = sp[k], hw[k]
        if s.S[0][1] > s.top_max: q_el = 0.0                          # the heat pump's own thermostat
        lo, hi = float(first[1][1][i]), float(first[1][2][i]); hp += int(q_el + q_d > .05 and not was); was = q_el + q_d > .05
        for m in range(15):
            if rule in ("today", "null", "part1", "early"):
                a = space_pump_should_run(plan_heat_now=bool(heats[k]), plan_heat_next=bool(heats[min(k + 1, 95)]), curve_driven=was or abs(curve[k]) > 0.01, zone_temps=s.T, floor_temp=lo, outdoor_temp=float(wx[0][i]))[0]
                idle += (not a) / 60; since += 1
                if rule in ("part1", "early") and not p.combi_tank_active:
                    h = new_stop(s, held, float(wx[0][i]), lo, hi, float(np.max(first[1][0])), 0.2 if rule == "early" else 0.0)   # the highest target of the day, not the night's
                    if h != held and (since >= 30 or min(s.T) < lo + 0.3 or float(wx[0][i]) < 0 or no_way_out(s)): held, since = h, 0
                want, age = a and not held, 99
            else: want = rails(rule, s, sp[k] + hw[k] > .05, sp[min(k + 1, 95)] + hw[min(k + 1, 95)] > .05, float(wx[0][i]), lo, hi, on, float(first[1][0][i])); age += 1
            if want != on and age >= 30: starts += int(want); on, age = want, 0
            s.step(on, q_el, q_d, float(wx[0][i]), float(wx[3][i]), i / 4 + m / 60, float(vt[k]) if vt is not None else set_t, 1 / 60); still += (not on) / 60
        bill += DT * (q_el + q_d) * px[i]; trace.append(list(s.T)); peak = max(peak, max(s.T) - hi); under += DT * (min(s.T) < lo - 0.05); cold += DT * max(0.0, lo - min(s.T))
    opt, h = first; z = np.array([[21.0] * s.n] + trace).T[:, None, :] if s.n > 1 else np.array([[21.0] * 1] + trace).T[:, None, :]
    pen, pull = opt._comfort_terms_batch(z.mean(axis=0), z[0], z[-1], *h[:4])
    unit = (float(np.percentile(px, 25)) / 4 + float(px.mean()) / 3) / 2; gain = s.held() - held0
    return dict(rule=full, four=four_way, real=real_em, tank=tank, bill=bill, end=-unit * gain, cheap=-float(np.percentile(px, 25)) / 4 * gain, limits=float(pen[0]), pull=float(pull[0]), number=bill - unit * gain + float(pen[0]) + float(pull[0]),
                missed=s.missed, idle=idle, under=under, cold=cold, peak=peak, starts=starts, still=still, hp=hp, solves=solves, kept=max(x[0] for x in s.S))

if __name__ == "__main__":
    rows, (k, n), out = json.load(open(sys.argv[1])), map(int, sys.argv[2].split("/")), sys.argv[3]
    rules = (sys.argv[4] if len(sys.argv) > 4 else "today,null,stop,rail,told,off").split(","); tanks = [float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else "50,65").split(",")]
    every = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    only = {tuple(x) for x in json.load(open(sys.argv[7]))} if len(sys.argv) > 7 else None      # [[row, tank, four], ...]: the listed cases alone
    todo = [(kind, name, w) for kind, name, w in rows if isinstance(w, dict) and not why_not(w["config"]) and not ("PART1" in os.environ and TM.ThermalParameters.from_config(w["config"]).combi_tank_active)][::every][k::n]
    with open(out, "w") as f:
        for q, (kind, name, w) in enumerate(todo):
            for tank in (tanks if every == 1 and "ALTERNATE" not in os.environ else [tanks[q % len(tanks)]]):
                pair = (q + k) % 2                                  # both valves on every row; the emitters' strength alternates
                for four in (False, True):
                    if only is not None and (f"{kind} {name}", tank, four) not in only: continue
                    for rule in rules:
                        t = time.time()
                        try: got = play(name, w, rule, four, (pair + four) % 2 == 0, 1 + four, tank)
                        except Exception as e: got = dict(rule=rule, four=four, tank=tank, error=f"{type(e).__name__}: {e}"[:200])
                        f.write(json.dumps(dict(row=f"{kind} {name}", climate=w["climate"], **got, cpu=round(time.time() - t, 1))) + "\n"); f.flush()
