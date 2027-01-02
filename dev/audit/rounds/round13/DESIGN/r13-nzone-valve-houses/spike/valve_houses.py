"""The proof of design/r13-nzone-valve-houses: the room law behind a throttling valve, with main's own emitter learner
in the loop. Not production code; it never merges.

Plant, weathers and law are the room law's own (`spike.py`, `recut-valve.txt` of design/r13-per-room-r5, unchanged).
New here: the emitters' strength is learned by the product's `EmitterLearner`, imported and fed one sample a half hour
as `build_cycle_sample` would; the valve's curve can be another one than the plan believes; the plan is made every
half hour.

Cells: the five valve cells that lost in `loop-2h.txt`. Full weather set: the nine of `recut-valve.txt`, seed 0 the
spike's own day, seed k drawn by default_rng(100 + k).
Warm-up: WARM days of today's code, planned every 2 h, sampled every half hour (E7 asks for ten days in shadow).
Measured: two days, planned every half hour, all arms from the same state. J = bill + comfort + the stores' end heat.

Readings, how the plan knows the house:
  main     as main does: a thermostat is open or closed (`hvac_action`); the curve follows the learned strengths
           (`valve_store.nzone_flow_set`) while the valve stays where it was set; a day's heat balance has no sun in it
  opening  a thermostat's opening by the room law's own line, from the room and its setpoint; the rest as main
  valve    as opening, and the plan knows the valve's curve exactly (a yardstick, no house can)
  shift    as opening, and the curve is moved by the product's own `ValveCurveShift`, read off the valve's outlet
  all      as shift, and the day's balance takes the sun that fell in the room off what the emitter gave
  stands   as all, but the shift stands until the next reading of a regulating valve: the product's lapses after an hour
  kept     as stands, and for every room temperature: the product's is left out while a room is over the valve's target
  ideal    as all, with the curve known exactly
  scaled   as all, with the outlet's sensor put on the tank's scale whenever the valve stands open (`Scale`); until then no shift
  steady   as scaled, with the shift used at every room temperature and not only while all rooms are under the target
  plain    as steady, without the sun in the day's balance
Arms: P today's code, F the first plan (one physics, every thermostat as found), R the room law, each with the reading it
plans on. N: P main again with the tank 0.05 K warmer at the start, the null pair; M: the same for R. D: R with
commands that may fall at every plan (the room law lets them rise at once and fall once a block, C4).
W: R with one start more in every plan, the plan that stands. R main is the gate lifted and nothing else.

Pass rule. A cell's number is the mean rise over today's code (P main) over the weathers.
  clears     the mean is not above the null pair's mean difference, and no room is further under its wanted temperature
             than today by more than the null pair's
  fails      the mean is above that, and above its own standard error: a rise that repeats
  open       between the two: more weathers needed
Single weathers that rise are listed whatever the mean says. Written before the first run, for R valve; R shift and
R all were added after four cells had been seen, and are held to the same rule.
Options, in the environment: METER=0 no heat meter; VALVE=written the valve holds the curve the plan asks for;
LITRES=35 a small buffer (8 substeps a half hour, 2 would not be stable); WARM=days;
REALK=3 the real valve stands that many kelvin over the curve its house needs; PROBE=-2 the outlet's sensor reads that many kelvin off, for the learner and the shift alike; SEEN=0.5 the share of the sun the day's balance knows of.
Run: python3 valve_houses.py check | proof <cells> <weathers> | budget <cells> <weathers> | rows <first> <last> <weathers>
`proof` takes the cells' names or "house|setpoints|model"; `rows` takes them by number out of all 84 valve rows of `loop-2h.txt`.
"""
import copy, ctypes, os, subprocess, sys, tempfile, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
from dataclasses import replace
import numpy as np
import spike as sp
from spike import DT, FREE, HOUSES, K, N, Case, found_of
from custom_components.heatpump_optimizer import emitter_learning as el, emitters, valve_store
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
from custom_components.heatpump_optimizer.zone_groups import ZoneGroupSpec

WARM = int(os.environ.get("WARM", "10"))
H = sp.H
WEATHER0 = (sp.OUT.copy(), sp.PRICE.copy(), sp.SUN.copy())
MODELS = dict(sp.MODELS, **{"one emitter -40%": dict(emerr=np.array([.6, 1., 1., 1.])), "one emitter +50%": dict(emerr=np.array([1.5, 1., 1., 1.]))})
METER, WRITTEN, LITRES = os.environ.get("METER", "1") == "1", os.environ.get("VALVE") == "written", float(os.environ.get("LITRES", "500"))
REALK = float(os.environ.get("REALK", "0"))
MINIMUM_K = 1.5                                   # the room law's lowest allowed room, under the wanted temperature (its `spike.py`)
PROBE, SEEN = float(os.environ.get("PROBE", "0")), float(os.environ.get("SEEN", "1"))
sp.C_TANK, sp.SUB = sp.C_TANK * LITRES / 500, 2 if LITRES > 200 else 8
ROWS = [f"{n}|{f}|{m}" for n in HOUSES for f in sp.FOUND for m, _ in sp.MODELS]
CELLS = {"small-open": ("one small emitter", "open", "emitters -15%"),
         "sun": ("sun in one room", "1 K over", "emitters -15%"),
         "small-wanted": ("one small emitter", "at wanted", "leaky light"),
         "equal": ("equal rooms", "at wanted", "leaky light"),
         "one-at-17": ("one room wanted at 17", "at wanted", "leaky light")}
SPIKE_RUN = sp.run
BELIEF = {}                                        # what the plan holds of the emitters and the valve: emerr, cl
MAIN_OPEN = el._open_parts


def opening_parts(specs, s):
    """The design's reading: a circuit gives what its thermostat leaves open."""
    return [0.0 if not s.water_moves[k] else 1.0 if s.thermostat_open[k] is None else s.thermostat_open[k] for k in range(len(specs))]


def weather(seed):
    out, price, sun = (a.copy() for a in WEATHER0)
    if seed:
        g = np.random.default_rng(100 + seed); d_out, f_sun, peak = g.uniform(-1.7, 1.8), g.uniform(.8, 1.4), g.uniform(2.3, 4.0)
        out, sun, price = out + d_out, sun * f_sun, np.where(price == 3.0, peak, price)
    sp.OUT[:], sp.PRICE[:], sp.SUN[:] = out, price, sun


_LIB = None


def _lib():
    global _LIB
    if _LIB is None:
        so = os.path.join(tempfile.mkdtemp(dir=os.environ.get("KDIR")), "kernel.so")
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kernel_rows.c")
        subprocess.run(["cc", "-O3", "-march=native", "-ffp-contract=off", "-fno-trapping-math", "-fno-math-errno", "-shared", "-fPIC", "-o", so, src], check=True)
        _LIB = ctypes.CDLL(so)
    return _LIB


def run(h, lay, heat, ceil, tgt=None, floor=0.0, copend=3.0, band=1.0, err=(1., 1.), track=False, st=None, i0=0, n=N, nb=4,
        cmd=None, head=None, emerr=1.0, cl=None, sh=0.0, over=0.0):
    """`spike.run` behind a valve, with the curve's slope `cl` and shift `sh` as arguments, and the tank and the pump's heat tracked."""
    B, f = heat.shape[0], lambda a: np.ascontiguousarray(a, float)
    ua, em, cap = h["ua"] * err[0], h["em"] * emerr, h["cap"] * err[1]
    T = np.broadcast_to(h["want"], (B, K)).astype(float).copy()
    S = T + np.where(h["slab"] > 0, h["ua"] * (h["want"] - sp.OUT[0]) / sp.KSLAB, 0); tk = np.full(B, 38.0)
    if st is not None:
        T, S, tk = (np.broadcast_to(a, (B,) + a.shape[1:]).copy() for a in st)
    out = np.zeros((B, 6)); Ts, lift, Hs = (np.zeros((B, N, K)), np.zeros((B, N)), np.zeros((B, N))) if track else (None,) * 3
    cs = np.array([DT, sp.PMAX, sp.C_TANK, sp.TANK_MAX, sp.WATER_MAX, sp.KSLAB, copend, band, floor, h["link"], h["fire"],
                   h["ua"].sum() / h["em"].sum() if cl is None else cl, sp.PRICE.mean(), sh, over])
    ds = [f(a) for a in (cs, sp.OUT, sp.PRICE, sp.SUN, sp.FIRE, ua, h["ua"], em, cap, h["want"], h["slab"], h["sun"], heat,
                         np.broadcast_to(ceil, (B, N, K)), np.zeros((B, N)) if tgt is None else np.broadcast_to(tgt, (B, N)))]
    p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)
    _lib().rows(B, N, K, sp.SUB, n, int(i0), *map(p, ds), p(T), p(S), p(tk), p(out), p(Ts), p(lift), p(Hs))
    r = tuple(out[:, j].copy() for j in range(5))
    return r + (Ts, lift, out[:, 5].copy(), (T, S, tk), Hs) if track else r


def case_eval(s, x, c, **k):
    X = np.atleast_2d(x); C = c if c.ndim == 3 else np.broadcast_to(c, (len(X), s.nb, K))
    q, t = s.split(X)
    return run(s.h, s.lay, q, C[:, s.blk], t, copend=s.cop, **{'floor': s.floor, **s.at, **BELIEF, **k})


sp.Case.eval = case_eval
CFG = {"main": ("calls", "main", 0), "opening": ("opening", "main", 0), "valve": ("opening", "valve", 0),
       "shift": ("opening", "shift", 0), "all": ("opening", "shift", 1), "stands": ("opening", "stands", 1), "kept": ("opening", "kept", 1), "ideal": ("opening", "valve", 1),
       "scaled": ("opening", "scaled", 1), "steady": ("opening", "steady", 1), "plain": ("opening", "steady", 0)}
SUN_KW = np.zeros(K)                                # the sun in each room now, kW, for the reading `all`
_ACC = el._DayWindow.accumulate


def _with_sun(w, specs, s, dt_h, unit_kw):
    _ACC(w, specs, s, dt_h, unit_kw)
    w.gains_kwh += SUN_KW * dt_h


el._DayWindow.accumulate = _with_sun


def params(h):
    """The house as its options give it: four groups behind a hand-set valve, 500 l, its nameplate at the configured emitters."""
    em, ua = h["em"], h["ua"]
    groups = tuple(ZoneGroupSpec(f"r{k}", f"R{k}", rooms=(f"climate.r{k}",), thermal_mass_kwh_per_k=float(h["cap"][k]), ua_share=float(ua[k]),
                                 emitter_share=float(em[k]), area_share=.25, sensor_entity=f"sensor.r{k}",
                                 adjacency=tuple((f"r{j}", h["link"] / K) for j in range(K) if j != k),
                                 **({} if not h["slab"][k] else dict(emitter_kind="slab", slab_mass_kwh_per_k=float(h["slab"][k]), slab_transfer_kw_per_k=sp.KSLAB)))
                   for k in range(K))
    p = ThermalParameters(heat_loss_coefficient=float(ua.sum()), zone_groups=groups, mixing_valve_mode="manual", buffer_tank_volume=LITRES,
                          max_electrical_power=float(em.sum()) * 15 / 3, cop_nominal=3.0, internal_gains=0.0, comfort_ceiling=float(h["want"].max() + 2))
    assert np.allclose(emitters.nzone_nameplate_uas(p), em)
    return p


def held(h, p, lr, z, curve, shift=0.0):
    """What the plan holds now: each room's conductance over the configured one, the slope of the valve's curve and its shift."""
    if lr is None:
        return {}
    got = lr.in_use(p)[0]
    em = np.array([emitters.nzone_first_ua(p, g) * s for g, (_, s) in zip(p.zone_groups, got)]) if got else h["em"]
    out = dict(emerr=em / h["em"])
    if curve != "valve":
        t = p.comfort_ceiling
        q = replace(p, emitter_output=got, emitter_evidence=1.0 if got else 0.0)
        out["cl"] = (valve_store.nzone_flow_set(q, (z * h["ua"])[None], [0.0], [t])[0] - t) / t
        out["sh"], out["over"] = shift, 1e3 if curve in ("kept", "steady") else 0.0
    return out


def separable(calls):
    """`room_history.separability` up to its fit: three days seen, calling between 5 and 95 % of the time, no twin above 0.9."""
    out = [True]
    c = np.array(calls[-14 * N:])
    for k in range(1, K):
        on = c[:, k].mean() if len(c) else 0
        ok = len(c) >= 144 and .05 <= on <= .95
        if ok:
            out.append(not any(np.std(c[:, j]) > 0 and abs(np.corrcoef(c[:, k], c[:, j])[0, 1]) > .9 for j in range(K) if j != k))
        else:
            out.append(False)
    return tuple(out)


def from_standing(s, last, now):
    """`Case.rule` with one start more: the plan that stands, moved on to now. Taken only where it is better, by the same judge."""
    best = s.rule()
    if last is None or (last[1] >= FREE).all():
        return best
    x, c, was = last; d, q = now - was, N // 4
    x = np.concatenate([x[d:], x[:d]]); c = np.array([c[min(now // q + b - was // q, len(c) - 1)] for b in range(s.nb)])
    c = s.descend(x, c); x = s.pump(x, c); r = s.eval(x, c)
    return (r, x, c) if r[0][0] < best[0][0][0] - sp.TOL * abs(s.open[0][0]) else best


class Scale:
    """The outlet's sensor on the tank's scale. A regulating valve's outlet moves as its curve does, and the slope drawn for it may be
    learned too steep: any move from none to the drawn one is the curve's. Once the tank has moved past that by the regulating margin,
    an outlet nearer the tank's move than the curve's was an open valve's. Both moments are drawn with the same slope, for the learner
    moves it without the valve. Water never leaves warmer than the tank, so the smallest gap between the sensors while the valve was
    open is their offset; a house whose valve never opened has none, and its curve is not read."""
    def __init__(s):
        s.ref, s.off = None, None

    def read(s, outlet, tank, t, out, cl):
        now = np.array([outlet, tank, t, out]); s.ref = now if s.ref is None else s.ref
        u, v, dt, do = now - s.ref; c = dt + cl * (dt - do)
        past = lambda x: max(min(c, 0.0) - x, x - max(c, 0.0), 0.0)
        if past(v) >= valve_store.VALVE_REGULATING_MARGIN_K:
            if abs(u - v) < past(u):
                gap = min(tank - outlet, s.ref[1] - s.ref[0]); s.off = gap if s.off is None else min(s.off, gap)
            s.ref = now
        elif abs(c) >= valve_store.VALVE_REGULATING_MARGIN_K:
            s.ref = now
        return outlet if s.off is None else outlet + s.off


def loop(h, arm, f, cop, plant, cfg, z=None, lr=None, calls=None, hour=0.0, days=2, every=.5, tank0=38.0, fixed=None, vs=None, sc=None):
    """`spike.house_loop` with the learner in it. -> dict(J, under, low, z, lr, calls, hour)."""
    global BELIEF
    reading, curve, sunny = CFG[cfg]; vs = copy.deepcopy(vs) or valve_store.ValveCurveShift(); sc = copy.deepcopy(sc) or Scale()
    T = h["want"][None].astype(float).copy(); st = (T, T + np.where(h["slab"] > 0, h["ua"] * (h["want"] - sp.OUT[0]) / sp.KSLAB, 0), np.array([tank0]))
    z, calls = np.ones(K) if z is None else z.copy(), list(calls or [])
    J, under, low, below, stand, last, part = 0.0, 0.0, 0.0, 0.0, None, None, int(round(every / DT))
    acc, drive, p0, t = np.zeros(K), np.zeros(K), params(h), float(h["want"].max() + 2)
    cl_valve = h["ua"].sum() / h["em"].sum()
    p = replace(p0, house_heat_loss_scale=float(z @ h["ua"] / h["ua"].sum())); sep = separable(calls)
    el._open_parts = opening_parts if reading == "opening" else MAIN_OPEN
    for b in range(days * N // part):
        i0 = b * part % N
        if b * part % (N // 4) == 0:
            stand = None
        BELIEF = dict(fixed) if fixed is not None else held(h, p, lr, z, curve, {"shift": vs.current(hour), "scaled": vs.current(hour), "steady": vs.current(hour), "kept": vs.shift_k, "stands": vs.shift_k}.get(curve, 0.0))
        if WRITTEN:
            cl_valve = held(h, p, lr, z, "main").get("cl", cl_valve)
        s = Case(h, "valve", st=st, i0=i0, cop=cop, stand=stand, loss=z, found=FREE if arm == "product" else f)
        _, x, c = s.rule() if arm in ("rule", "falls") else from_standing(s, last, b * part) if arm == "stood" else (0, s.x0, s.free)
        c = np.tile(f, (s.nb, 1)) if arm == "product" else c
        if arm in ("rule", "stood"):
            c = np.array(c); c[0] = c[0] if stand is None else np.maximum(c[0], stand); stand = c[0]
        last = (x, c, b * part)
        r = s.eval(x, c, track=True, n=part, **{**dict(err=(1., 1.), emerr=1.0), **plant, "cl": cl_valve, "sh": REALK, "over": 1e3})
        m = s.eval(x, c, track=True, n=part)
        acc = acc + (r[5] - m[5])[0, part - 1] * h["cap"]
        drive = drive + (h["ua"] * (r[5][0, :part] - sp.OUT[(np.arange(part) + i0) % N][:, None])).sum(0) * DT
        if (b + 1) * part % (N // 4) == 0:
            z, acc, drive = np.clip(z - acc / np.maximum(drive, 1e-6), .3, 3.), np.zeros(K), np.zeros(K)
            p = replace(p0, house_heat_loss_scale=float(z @ h["ua"] / h["ua"].sum())); sep = separable(calls)
        for j in range(part) if lr is not None else ():
            w, rooms, tank, heat = (i0 + j) % N, r[5][0, j], float(r[6][0, j]), float(r[9][0, j] / DT)
            o = np.clip(c[s.blk[j]] - rooms + .5, 0, 1); call = (o > .05).astype(float); hour += DT
            said = o if reading == "opening" else call; calls.append(call); outlet = min(tank, t + cl_valve * (t - sp.OUT[w]) + REALK)
            SUN_KW[:] = h["sun"] * sp.SUN[w] * sunny * SEEN; outlet += PROBE
            if curve in ("shift", "kept", "stands", "scaled", "steady"):
                slope = held(h, p, lr, z, "main")["cl"]; line = t + slope * (t - sp.OUT[w])
                outlet = sc.read(outlet, tank, t, float(sp.OUT[w]), slope) if curve in ("scaled", "steady") else outlet
                if curve not in ("scaled", "steady") or sc.off is not None:
                    vs.observe(outlet, tank, tuple(map(float, rooms)), t, line, mode="manual", max_flow_c=p.buffer_max_temp, now_h=hour)
            lr.observe(p, el.make_sample(
                p, hour, tank_c=tank, outlet_c=outlet, rooms_c=tuple(map(float, rooms)), outdoor_c=float(sp.OUT[w]),
                pump_heat_kw=heat, pump_on=heat > .05, has_heat_meter=METER, has_outlet=True, unmetered_heat=bool(h["fire"] and sp.FIRE[w]), water_moves=tuple(bool(v > 0) for v in said),
                thermostat_open=tuple(map(float, said)), separable=sep)._replace(tank_loss_kw=0.002 * (tank - 20)))
        J, under, st = J + float(r[1][0] + r[2][0]), under + float(r[4][0]), r[8]
        low = min(low, float((r[5][0, :part] - h["want"]).min()))
        below += DT * float(np.maximum(h["want"] - MINIMUM_K - r[5][0, :part], 0).sum()) / K
    return dict(J=J, under=under, low=low, below=below, z=z, lr=lr, calls=calls, hour=hour + 24.0, vs=vs, sc=sc)


def strengths(h, plant, got):
    """Learned over true, room by room, and the learner's own uncertainty."""
    lr = got["lr"]; over = held(h, params(h), lr, got["z"], "valve")["emerr"] / (np.ones(K) * plant.get("emerr", 1.0))
    return " ".join(f"{v:.2f}" for v in over) + " sd " + " ".join(f"{v:.2f}" for v in lr.rel_uncertainties()) + f" windows {lr.count} days {min(lr.zone_counts)}-{max(lr.zone_counts)}"


def setting(cell, seed):
    global BELIEF
    name, found, model = CELLS.get(cell) or cell.split("|"); weather(seed); h = HOUSES[name]; f = found_of(h, found)
    BELIEF = {}
    return h, f, dict(MODELS[model]), Case(h, "valve", found=f).cop


ARM = {"R": "rule", "M": "rule", "D": "falls", "W": "stood", "F": "first"}
ARMS = [("P", "main"), ("N", "main"), ("R", "all"), ("P", "all"), ("R", "main"), ("R", "valve"), ("R", "shift"), ("R", "opening")]   # the last three on weathers 0 to 2


def proof(cell, seed, arms=None):
    h, f, plant, cop = setting(cell, seed); t0, warm = time.process_time(), {}
    for a, cfg in arms or ARMS[:None if seed < 3 else 5]:
        if cfg not in warm:
            warm[cfg] = loop(h, "product", f, cop, plant, cfg, lr=el.EmitterLearner(), days=WARM, every=2.0)
            print(f"{cell} w{seed} learned {cfg:8s}{strengths(h, plant, warm[cfg])} loss {np.round(warm[cfg]['z'], 2)} shift {warm[cfg]['vs'].shift_k:+.1f} offset {warm[cfg]['sc'].off}", flush=True)
        w = warm[cfg]
        if os.environ.get("WARMONLY"):
            continue
        r = loop(h, ARM.get(a, "product"), f, cop, plant, cfg, w["z"], copy.deepcopy(w["lr"]), w["calls"], w["hour"], tank0={"N": 38.05, "M": 38.05, "O": 37.95}.get(a, 38.0), vs=w["vs"], sc=w["sc"])
        print(f"{cell} w{seed} {a} {cfg:8s} J {r['J']:9.3f} under {r['under']:7.3f} coldest {r["low"]:+.3f} below {r["below"]:.3f} cpu {time.process_time() - t0:.0f}", flush=True)


BUDGET = {"exact": {}, "one_m20": dict(emerr=(.8, 1, 1, 1)), "one_p25": dict(emerr=(1.25, 1, 1, 1)), "rest_m10": dict(emerr=(1, .9, .9, .9)),
          "curve_m3K": dict(sh=-3.0), "curve_p3K": dict(sh=3.0)}


def budget(cell, seed):
    """What the law can carry: loss, emitters and curve right, then one of them wrong. To be read against P main of the proof."""
    h, f, plant, cop = setting(cell, seed); t0 = time.process_time()
    em, z, cl = np.ones(K) * plant.get("emerr", 1.0), np.ones(K) * plant.get("err", (1., 1.))[0], h["ua"].sum() / h["em"].sum()
    for name, e in BUDGET.items():
        if name not in os.environ.get("ERRS", name).split(","):
            continue
        for a, arm in (("R", "rule"),) + ((("P", "product"), ("F", "first"), ("D", "falls")) if name == "exact" else ()):
            r = loop(h, arm, f, cop, plant, "ideal", z, fixed=dict(emerr=em * np.array(e.get("emerr", 1.0)), cl=cl, sh=e.get("sh", 0.0), over=1e3))
            print(f"{cell} w{seed} {a} {name:9s} J {r['J']:9.3f} under {r['under']:7.3f} coldest {r["low"]:+.3f} below {r["below"]:.3f} cpu {time.process_time() - t0:.0f}", flush=True)


def check():
    """This loop without the learner against `recut-valve.txt` section 2: every 2 h, J of today's code and rule minus it."""
    g, worst = np.random.default_rng(1), 0.0
    for name, h in HOUSES.items():                 # the row-parallel kernel against the room law's own
        for n in (1, 4, N):
            for B in (1, 5, 49):
                q, c, t = g.uniform(0, 6, (B, N)), g.uniform(17, 24, (B, N, K)), g.uniform(19, 24, (B, N))
                k = dict(band=g.uniform(.5, 2), err=(1.15, .85), emerr=.85, track=True, i0=int(g.integers(N)), n=n,
                         st=(g.uniform(17, 23, (1, K)), g.uniform(20, 30, (1, K)), g.uniform(25, 50, 1)))
                a, b = SPIKE_RUN(h, "valve", q, c, t, **k), run(h, "valve", q, c, t, **k)
                worst = max([worst] + [float(np.abs(x - y).max()) for x, y in zip([*a[:6], a[7], *a[8]], [*b[:6], b[7], *b[8]])])
    print(f"kernel_rows.c against kernel.c: greatest difference {worst:.1e}", flush=True)
    for cell, seed, want in (("small-open", 0, (943.56, 2.52)), ("small-open", 2, (1105.21, 20.88)), ("sun", 0, (146.31, 1.53)), ("sun", 2, (192.26, 5.36))):
        h, f, plant, cop = setting(cell, seed); t0 = time.process_time()
        w = loop(h, "product", f, cop, plant, "valve", every=2.0)
        p, r = (loop(h, a, f, cop, plant, "valve", w["z"], every=2.0) for a in ("product", "rule"))
        print(f"{cell} w{seed} today {p['J']:.2f} rule minus today {r['J'] - p['J']:+.2f}   on record {want[0]:.2f} {want[1]:+.2f}   cpu {time.process_time() - t0:.0f}", flush=True)


if __name__ == "__main__":
    _lib(); what = sys.argv[1]
    if what == "check":
        check()
    else:
        cells = ROWS[int(sys.argv[2]):int(sys.argv[3])] if what == "rows" else sys.argv[2].split(",")
        arms = [tuple(a.split()) for a in os.environ["ARMS"].split(",")] if "ARMS" in os.environ else None
        for seed in map(int, sys.argv[-1].split(",")):
            for cell in cells:
                budget(cell, seed) if what == "budget" else proof(cell, seed, arms)
