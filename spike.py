"""Spike for design/nzone-solver: does one K-zone form reproduce the legacy arithmetic bit for bit, and does the
state boundary carry an analytic gradient? Run: python3 spike.py <repo checkout> [carry|comfort|override]. Never merges."""
import os, sys, time
root = sys.argv[1]
for p in ("custom_components", "tests", "tests/hastub"):
    sys.path.insert(0, os.path.join(root, p))
import numpy as np
from profiles import house
from heatpump_optimizer import optimizer as o, thermal_model as tm, valve_store
from heatpump_optimizer.batchmath import row_sums

rng = np.random.default_rng(12)


def opt_for(**kw):
    params = tm.ThermalParameters.from_config(house(dhw=False, **kw))
    return o.HeatPumpOptimizer(tm.ThermalModel(params), o.OptimizationConfig())


def zone_sums(x):  # [B, K, n] -> [B, K] through the 2-D row_sums
    b, k, n = x.shape
    return row_sums(x.reshape(b * k, n)).reshape(b, k)


def comfort(air, target, low, high, band, share, weight, l1, pull):  # air [B,K,n]; the rest [K,n]; share [K]
    under, over = np.maximum(0, low - air), np.maximum(0, air - high)
    qu, qo, lu, lo, pl = (zone_sums(v) for v in (under**2, over**2, under, over, ((air - target) / band) ** 2))
    quad = lin = near = 0.0
    for k in range(air.shape[1]):  # plain left-to-right adds, never sum(): the legacy order
        quad = quad + share[k] * qu[:, k] * 10.0 + share[k] * qo[:, k] * 10.0
        lin, near = lin + lu[:, k], near + share[k] * pl[:, k]
    for k in range(air.shape[1]):
        lin = lin + lo[:, k]
    return weight * quad + weight * lin * l1, pull * weight * near


def part_a():
    n, B = 96, 400
    opt = opt_for(two_zone=True)
    T, lo_, hi = (np.full(n, 21.0) + rng.normal(0, .3, n), np.full(n, 19.0), np.full(n, 23.0))
    band = np.maximum(T - lo_, 1.0)
    air = rng.normal(21, 2.5, (B, 2, n + 1))
    old = opt._comfort_terms_batch(air[:, 0], air[:, 0], air[:, 1], T, lo_, hi, band)
    two = [np.stack([v, v]) for v in (T, lo_, hi, band)]
    new = comfort(air[:, :, 1:], *two, [0.5, 0.5], opt.config.comfort_weight,
                  o._COMFORT_FLOOR_L1 * opt._floor_l1_scale, 2 * o._COMFORT_PULL_TWO_ZONE)
    print("A comfort K=2 bit-equal: penalty %d/%d pull %d/%d" % ((old[0] == new[0]).sum(), B, (old[1] == new[1]).sum(), B),
          "max rel", float(np.max(np.abs(old[0] / new[0] - 1))), "| pulls", o._COMFORT_PULL_SINGLE_ZONE, o._COMFORT_PULL_TWO_ZONE)
    opt1 = opt_for(two_zone=False)
    old = opt1._comfort_terms_batch(air[:, 0], air[:, 0], air[:, 0], T, lo_, hi, band)
    new = comfort(air[:, :1, 1:], *(v[:1] for v in two), [1.0], opt1.config.comfort_weight, o._COMFORT_FLOOR_L1,
                  o._COMFORT_PULL_SINGLE_ZONE)
    print("A comfort K=1 bit-equal: penalty %d/%d pull %d/%d" % ((old[0] == new[0]).sum(), B, (old[1] == new[1]).sum(), B))
    # split invariance: one zone cut into K equal copies
    for K in (1, 2, 8, 32):
        a = np.repeat(air[:, :1, 1:], K, axis=1); r = [np.repeat(v[:1], K, axis=0) for v in two]
        q = comfort(a, *r, [1 / K] * K, 5.0, 0.0, .25)[0][0]; lin = comfort(a, *r, [0.0] * K, 5.0, 1.0, .25)[0][0]
        print(f"   split K={K}: quadratic {q:.6f} linear {lin:.6f}")
    a = rng.normal(21, 2, (97, 32, 96)); r = [np.tile(v[:1], (32, 1)) for v in two]
    t = time.perf_counter()
    for _ in range(20): comfort(a, *r, [1 / 32] * 32, 5.0, 1.0, .25)
    print("   B=97 K=32 n=96: %.2f ms a call" % ((time.perf_counter() - t) * 50))


def part_b():
    for two_zone in (True, False):
        opt = opt_for(two_zone=two_zone, mixing_valve_mode="smart_read"); p = opt.model.params
        bad = 0
        for _ in range(3000):
            v = rng.uniform(10, 60, 5)
            s = tm.ThermalState(room_temperature=v[0], slab_temperature=v[1], upper_floor_temperature=v[2],
                                lower_floor_temperature=v[3], buffer_tank_temperature=v[4], outdoor_temperature=0.)
            zones = ([(p.upper_floor_thermal_mass, v[2]), (p.lower_floor_thermal_mass, v[3])] if two_zone
                     else [(p.room_thermal_mass, v[0])])
            e = p.slab_thermal_mass * min(v[1], 26.)
            for c, t in zones: e = e + c * min(t, 21.)
            e = e + p.buffer_tank_thermal_mass * min(v[4], 45.)
            bad += e != opt._stored_thermal_energy(s, caps={"slab": 26., "room": 21., "buffer": 45.})
        print(f"B stored energy two_zone={two_zone}: {bad} of 3000 differ")


def demand(model, zones, G, state_t, slab_t, target, w, dt, ks):
    """K zones: (ua, solar kW, internal kW, exposure, air mass, slab mass or None)."""
    out, wind, rain = w; total = None
    for k, (ua, sun, gain, ex, c, cs) in enumerate(zones):
        u = model.effective_heat_loss_coefficient(ua, wind * ex, rain * ex)
        q_in = 0.0
        for j in range(len(zones)):
            if j != k: q_in = q_in + G[k][j] * (state_t[j] - state_t[k])
        if cs is None:
            q = u * (target[k] - out) - sun - gain - q_in + c * (target[k] - state_t[k]) / dt
        else:
            need = u * (target[k] - out) - sun - gain - q_in
            goal = target[k] + max(0.0, need) / ks + 2.0 * (target[k] - state_t[k])
            q = ks * (slab_t[k] - state_t[k]) + cs * (goal - slab_t[k]) / dt
        q = max(0.0, q); total = q if total is None else total + q
    return total


def part_c():
    opt = opt_for(two_zone=True); m, p = opt.model, opt.model.params; bad = 0; worst = 0.
    for _ in range(4000):
        t = rng.uniform(17, 24, 2); sl = rng.uniform(18, 32); out, wind, rain, sun = rng.uniform(-15, 12), rng.uniform(0, 12), rng.uniform(0, 3), rng.choice([0., rng.uniform(0, 600)])
        s = tm.ThermalState(room_temperature=t[0], upper_floor_temperature=t[0], lower_floor_temperature=t[1], slab_temperature=sl, outdoor_temperature=out)
        su, slw = m.solar_gain_per_zone(sun)
        r = p.upper_floor_area_ratio
        zs = [(p.upper_floor_heat_loss, su, p.internal_gains * r, 1.0, p.upper_floor_thermal_mass, None),
              (p.lower_floor_heat_loss_learned, slw, p.internal_gains * (1.0 - r), .5, p.lower_floor_thermal_mass, p.slab_thermal_mass)]
        G = [[0, p.inter_zone_transfer], [p.inter_zone_transfer, 0]]
        a = o._thermostat_demand_two_zone(m, s, 21., out, wind, rain, sun, .25, p.slab_heat_transfer_floored)
        b = demand(m, zs, G, t, [0, sl], [21., 21.], (out, wind, rain), .25, p.slab_heat_transfer_floored)
        bad += a != b; worst = max(worst, abs(a - b))
    print(f"C thermostat demand K=2: {bad} of 4000 differ, worst {worst:.2e} kW")


def part_d():
    """Adjoint over the umbrella's Schur step, against central differences."""
    for K, n in ((8, 24), (32, 96)):
        dt = .25; slab = np.arange(K) % 2 == 0
        c = rng.uniform(.3, 3, K); cs = np.where(slab, rng.uniform(2, 6, K), 0.); ks = np.where(slab, rng.uniform(.1, .5, K), 0.)
        U = rng.uniform(.01, .06, K); G = np.triu(rng.uniform(0, .3, (K, K)), 1); G = G + G.T
        den = np.where(slab, cs + dt * ks, 1.); al = dt * ks / den; ke = ks * cs / den; be = np.where(slab, dt / den, 0.)
        Sinv = np.linalg.inv(np.diag(c + dt * (U + G.sum(1) + ke)) - dt * G)
        m_air = np.where(slab, al, 1.)
        def roll(q):
            a, s = np.full(K, 20.5), np.where(slab, 24., 20.5); A = [a]
            for i in range(n):
                a2 = Sinv @ (c * a + dt * (U * -5. + ke * s + m_air * q[i])); s = (1 - al) * s + al * a2 + be * q[i]; a = a2; A.append(a)
            return np.array(A), s
        def J(q):
            A, s = roll(q); d = np.maximum(0, 21. - A[1:]); return 5 * np.sum(d ** 2) * 10 / K + 3 * np.sum(np.maximum(0, 21 - A[-1]) * c) + np.sum(np.maximum(0, 26. - s) * cs)
        q = rng.uniform(0, .3, (n, K)); A, s = roll(q)
        t0 = time.perf_counter()
        gA = np.zeros((n + 1, K)); gA[1:] = -100 / K * np.maximum(0, 21. - A[1:]); gA[-1] -= 3 * c * (A[-1] < 21); ls = -cs * (s < 26.); la = gA[n]
        g = np.empty((n, K))
        for i in range(n - 1, -1, -1):
            r = Sinv.T @ (la + al * ls); g[i] = dt * m_air * r + be * ls
            la, ls = c * r + gA[i], dt * ke * r + (1 - al) * ls
        t1 = time.perf_counter(); err = 0.
        for _ in range(60):
            i, k = rng.integers(n), rng.integers(K); e = np.zeros((n, K)); e[i, k] = 1e-5
            err = max(err, abs((J(q + e) - J(q - e)) / 2e-5 - g[i, k]))
        t2 = time.perf_counter(); J(q); t3 = time.perf_counter()
        print(f"D adjoint K={K} n={n}: worst error {err:.1e}, |g| max {np.abs(g).max():.2f}; one sweep {1e3*(t1-t0):.2f} ms, forward-difference gradient {(n*K+1)*(t3-t2):.1f} s")

def part_e():
    """The carried flat-price day: the solver's plan per BLAS kernel (set OPENBLAS_CORETYPE), and the fixed charge."""
    import physics_metamorphic as pm
    r = pm._flat_solve(False, "smart_read", 0.0, 1.5, carnot=True); buf = r.buffer_temp_trajectory
    print("E flat day: objective %.4f saving %.4f buffer %.2f->%.2f" % (r.objective_value, r.predicted_savings, buf[0], buf[-1]))
    if hasattr(pm, "_fixed_charge"):
        booked, control, text = pm._fixed_charge()
        print("  fixed charge", {k: round(float(v), 4) for k, v in booked.items()}, "at the end COP", {k: round(float(v), 4) for k, v in control.items()}, text)

# --- Revision 2: the comfort order per group, and the held state with one target per zone ---
_PAIRS = (("comfort_temp_day", "comfort_day_c"), ("comfort_temp_night", "comfort_night_c"))


def own_bands(cfg, own):
    """One group's own figures as config fields, before any mode; an unset one is the house's."""
    lo, hi = own.get("comfort_min_c", cfg.min_temp), own.get("comfort_max_c", cfg.max_temp)
    out = {"min_temp": lo, "max_temp": hi}
    clip = lambda v: min(max(v, lo), hi)
    for name, key in _PAIRS:
        house_v, g = getattr(cfg, name), own.get(key)
        out[name] = clip(house_v if g is None else g)
        week, hol = getattr(cfg, name + "_weekend"), name.replace("comfort_temp", "holiday_comfort")
        if week is not None:
            out[name + "_weekend"] = clip(week if g is None else week + g - house_v)
        if (h := getattr(cfg, hol)) is not None:  # a cap: never raises a group with its own figure
            out[hol] = h if g is None else min(h, out[name])
    out["target_temp"] = clip(cfg.target_temp + out["comfort_temp_day"] - cfg.comfort_temp_day)
    return out


def zone_band(cfg, own, state, widen_by):
    """solve_bands' two rules on the group's own figures; leaving never raises one of them."""
    from dataclasses import replace
    from heatpump_optimizer import away
    mine = own_bands(cfg, own); src = replace(cfg, **mine)
    capped = {n: min(v, mine.get(n, v)) for n, v in away._setback_fields(src, state).items()}
    from types import SimpleNamespace
    band, _ = away.solve_bands(replace(src, **capped), SimpleNamespace(dhw_min_temp=45., dhw_idle_min_temp=40.), None, widen_by)
    return {**mine, **band}


def part_f():
    from dataclasses import replace
    from datetime import datetime
    from types import SimpleNamespace
    from heatpump_optimizer import away
    thermal = SimpleNamespace(dhw_min_temp=45., dhw_idle_min_temp=40.)
    gone = away.AwayState(active=True, target_temperature=16.)
    day0 = datetime(2026, 12, 24)
    fig = lambda c: tuple(round(x, 2) for h in (12, 2) for w in [day0.replace(hour=h)]
                          for x in (c.get_comfort_temp(h, w), c.get_temp_bounds(h, w)[0]))
    cold = dict(comfort_min_c=16., comfort_day_c=17., comfort_night_c=16.5)
    warm = dict(comfort_min_c=21., comfort_day_c=22.5, comfort_night_c=22.)
    store = dict(comfort_min_c=13., comfort_day_c=14., comfort_night_c=14.)
    hol = dict(holiday_dates=frozenset({day0.date()}), holiday_comfort_day=17., holiday_comfort_night=16.)
    for name, house_kw, own, state, widen in (
        ("no mode, cold", {}, cold, None, ()), ("economy, cold", {}, cold, None, (1.5,)),
        ("economy, house 17, cold", {"min_temp": 17.}, cold, None, (1.5,)),
        ("economy+window, cold", {}, cold, None, (1.5, 1.)), ("economy, store", {}, store, None, (1.5,)),
        ("away 16, cold", {}, cold, gone, ()), ("away 16, warm", {}, warm, gone, ()),
        ("away 16, store", {}, store, gone, ()), ("away 16+economy, cold", {}, cold, gone, (1.5,)),
        ("holiday 17/16, cold", hol, cold, None, ()), ("holiday 17/16, warm", hol, warm, None, ()),
        ("holiday 17/16, store", hol, store, None, ()),
        ("null economy+window", {}, {}, None, (1.5, 1.)), ("null away", {}, {}, gone, ()), ("null holiday", hol, {}, None, ()),
    ):
        cfg = replace(o.OptimizationConfig(), **house_kw)
        house_cfg = replace(cfg, **away.solve_bands(cfg, thermal, state, widen)[0])
        mine = own_bands(cfg, own); off = mine["min_temp"] - cfg.min_temp; dt = own.get("comfort_day_c", cfg.comfort_temp_day) - cfg.comfort_temp_day
        dn = own.get("comfort_night_c", cfg.comfort_temp_night) - cfg.comfort_temp_night
        add = lambda n, d: {} if getattr(house_cfg, n) is None else {n: getattr(house_cfg, n) + d}
        old = replace(house_cfg, **add("min_temp", off), **add("unwidened_min_temp", off), **add("comfort_temp_day", dt),
                      **add("comfort_temp_night", dn), **add("holiday_comfort_day", dt), **add("holiday_comfort_night", dn))
        new = replace(cfg, **zone_band(cfg, own, state, widen))
        print(f"F {name:24s} [day target, floor, night target, floor] house {fig(house_cfg)} offset-last {fig(old)} own-first {fig(new)}")
        if not own: assert fig(new) == fig(house_cfg)
        object.__setattr__(house_cfg, "zone_shift_c", 0.0)
        assert fig(zone_config(house_cfg, own, own_figures(cfg, own, away._setback_target(state), widen))) == fig(new), name  # revision 3


def part_g():
    """Steady need of a held house with one target per zone; W = calm weather, no sun."""
    m = opt_for(two_zone=True).model; p = m.params; w = (-5., 0., 0.); ks = p.slab_heat_transfer_floored
    c, cs = p.lower_floor_thermal_mass, p.slab_thermal_mass; ua = p.lower_floor_heat_loss; g = p.inter_zone_transfer
    print(f"G zone UA {ua:.4f} kW/K, exchange {g:.3f} kW/K, slab transfer {ks:.3f} kW/K, out -5")
    G = [[0, g], [g, 0]]
    def held(temps, slabs, exchange=True):
        s = []
        for k in range(2):
            q = m.effective_heat_loss_coefficient(ua, 0., 0.) * (temps[k] - w[0]) - (G[k][1 - k] * (temps[1 - k] - temps[k]) if exchange else 0.)
            s.append(temps[k] + max(0., q) / ks if slabs else 0.)
        return s
    def need(temps, target, slabs, exchange=True):
        zs = [(ua, 0., 0., 1., c, cs if slabs else None)] * 2
        return demand(m, zs, G, temps, held(temps, slabs, exchange), target, w, .25, ks)
    for slabs in (False, True):
        for d in (0., -2., -5., 1.):
            t = [21., 21. + d]
            print(f"  slabs={slabs} offset {d:+.0f}: own targets {need(t, t, slabs):.2f} kW, scalar target {need(t, [21., 21.], slabs):.2f} kW,"
                  f" slab without exchange {need(t, t, slabs, False):.2f} kW")
    # a sagging house: which path of held temperatures needs no heat at its low end, and grows with it?
    for out in (-5., 18.):
        w = (out, 0., 0.); t = [21., 16.]
        lo = min(out, min(t)); a = [need([x, x - 5.], [x, x - 5.], True) for x in np.linspace(min(out, t[0]), t[0], 200)]
        b = [need([min(q, x) for q in t], [min(q, x) for q in t], True) for x in np.linspace(lo, max(t), 200)]
        print(f"  sag at {out:+.0f} C, targets 21/16: common offset, need at the low end {a[0]:.2f} kW; capped at own target {b[0]:.2f} kW,"
              f" smallest step up {min(np.diff(b)):+.4f} kW")
    # settlement: a plan that delivers every zone its own target
    u = m.effective_heat_loss_coefficient(ua, 0., 0.); t = [21., 16.]
    print(f"  shortfall of a plan at its own targets 21/16: own {sum(max(0., u*(x+5.)) - max(0., u*(x+5.)) for x in t):.2f} kW, house target {sum(max(0., u*26.) - max(0., u*(x+5.)) for x in t):.2f} kW")



# --- Revision 3: an override made after solve_bands reaches every group ---
_FAMILY = {"comfort_day_c": ("comfort_temp_day", "comfort_temp_day_weekend", "holiday_comfort_day", "target_temp"),
           "comfort_night_c": ("comfort_temp_night", "comfort_temp_night_weekend", "holiday_comfort_night")}
_GAP = 0.5  # raised_floor's own gap under the ceiling


def _mid(v, lo, hi):
    return min(max(v, lo), hi)


def own_figures(cfg, own, away=None, widen_by=()):
    """zone_bands' entry: ONLY the fields the group's stored figures decide; {} for a group that stores none."""
    if not own:
        return {}
    lo, hi = own.get("comfort_min_c"), own.get("comfort_max_c"); out = {}
    top = hi if hi is not None else cfg.max_temp if lo is None else max(cfg.max_temp, lo + _GAP)
    bot = lo if lo is not None else cfg.min_temp if hi is None else min(cfg.min_temp, hi - _GAP)
    if lo is not None: out["min_temp"] = lo
    for key, names in _FAMILY.items():
        if (g := own.get(key)) is None: continue
        every, week, hol = names[:3]; fig = out[every] = _mid(g, bot, top); move = g - getattr(cfg, every)
        if (v := getattr(cfg, week)) is not None: out[week] = _mid(v + move, bot, top)
        if (v := getattr(cfg, hol)) is not None: out[hol] = min(v, fig)
        if "target_temp" in names: out["target_temp"] = _mid(cfg.target_temp + move, bot, top)
    cap = out.get("target_temp", _mid(cfg.target_temp, bot, top))  # before away
    if away is not None: out = {n: min(v, away) for n, v in out.items()}
    if widen_by and lo is not None:
        f = out["unwidened_min_temp"] = out["min_temp"]; out["min_temp"] = min(f, max(15.0, f - sum(widen_by)))
    if hi is not None: out["max_temp"] = hi
    return {**out, "mold_cap_c": cap}


def zone_config(cfg, own, entry):
    """What the solve reads for one group. entry None: no bands were applied, so own_figures(cfg) stands in."""
    from dataclasses import replace
    if not own: return cfg
    e = own_figures(cfg, own) if entry is None else entry
    s, out = cfg.zone_shift_c, {}
    lo, hi = e.get("unwidened_min_temp", e.get("min_temp")), e.get("max_temp")
    for key, names in _FAMILY.items():
        for n in names:
            v = getattr(cfg, n)
            if own.get(key) is not None: v = None if n not in e else e[n] + s
            elif v is not None:  # the house's, override included, inside the bounds the group stores
                w = v - s
                if lo is not None and not n.startswith("holiday"): w = max(w, lo)
                if hi is not None: w = min(w, hi)
                if w != v - s: v = w + s
            out[n] = v
    if lo is None:
        for n in ("min_temp", "unwidened_min_temp"):
            v = getattr(cfg, n); out[n] = v if v is None or hi is None else min(v, hi - _GAP)
        out["max_temp"] = cfg.max_temp if hi is None else hi
    else:
        out["min_temp"], out["unwidened_min_temp"] = e["min_temp"], e.get("unwidened_min_temp")
        out["max_temp"] = max(cfg.max_temp, lo + _GAP) if hi is None else hi
    return replace(cfg, **out)


def part_h():
    import dataclasses, itertools
    from datetime import datetime
    from types import SimpleNamespace
    from heatpump_optimizer import away, price_tiles, whatif
    @dataclasses.dataclass
    class Cfg(o.OptimizationConfig):
        zones: tuple = ()
        zone_bands: tuple = ()
        zone_shift_c: float = 0.0
    real_casts = whatif.OVERRIDE_CONFIG_CASTS
    whatif.OVERRIDE_CONFIG_CASTS = (*real_casts, ("zone_shift_c", float))
    thermal = SimpleNamespace(dhw_min_temp=45., dhw_idle_min_temp=40.)
    day = datetime(2026, 12, 24)  # a Thursday
    def fig(c, when=day):
        return tuple(round(f, 2) for h in (12, 2) for w in [when.replace(hour=h)] for f in (c.get_comfort_temp(h, w), c.get_temp_bounds(h, w)[0]))
    groups = {"none": {}, "cold": dict(comfort_min_c=16., comfort_day_c=17., comfort_night_c=16.5), "minimum 22 only": dict(comfort_min_c=22.),
              "maximum 18 only": dict(comfort_max_c=18.), "day 23 only": dict(comfort_day_c=23.)}
    names, zones = list(groups), tuple(groups.values())
    def banded(cfg, state=None, widen=()):
        t = away._setback_target(state)
        return dataclasses.replace(cfg, **away.solve_bands(cfg, thermal, state, widen)[0], zone_bands=tuple(own_figures(cfg, z, t, widen) for z in cfg.zones))
    def solved(cfg, ask):  # what the solve reads after the REAL scratch_copies
        c, _ = whatif.scratch_copies(cfg, thermal, ask)
        return [zone_config(c, z, c.zone_bands[k] if c.zone_bands else None) for k, z in enumerate(c.zones)], c
    def tiles(cfg, shifted=True):
        low, high, _ = (dict(v) for _, v in price_tiles.specs(cfg, 6.0))
        return [{**v, **({"zone_shift_c": d} if shifted and cfg.zones else {})} for v, d in ((low, -1.), (high, 1.))]
    base = Cfg(zones=zones); gone = away.AwayState(active=True, target_temperature=16.)
    def show(title, cfg, ask):
        got, c = solved(cfg, ask); print("H", title, "| house", fig(c), "|", "; ".join(f"{n} {fig(g)}" for n, g in zip(names, got)))
    print("H figures: day target, day floor, night target, night floor")
    rec = banded(base); low, high = tiles(rec)
    show("plan", rec, {}); show("tile -1", rec, low); show("tile +1", rec, high)
    show("economy plan", banded(base, None, (1.5,)), {})
    ask = dict(min_temp=18., comfort_temp_day=19.)
    show("not away, min 18 day 19", base, ask); show("away 16", banded(base, gone), {}); show("away 16, min 18 day 19", banded(base, gone), ask)
    # every target of every group moves by the tile's degree, no floor moves, over modes x schedules x groups
    TARGETS = [n for f in _FAMILY.values() for n in f]
    def moved(cfg, **kw):
        a = solved(cfg, {})[0]; bad = 0
        for t, d in zip(tiles(cfg, **kw), (-1., 1.)):
            for x, y in zip(a, solved(cfg, t)[0]):
                bad += any(getattr(x, n) is not None and abs(getattr(y, n) - getattr(x, n) - d) > 1e-9 for n in TARGETS)
                bad += (x.min_temp, x.max_temp, x.unwidened_min_temp) != (y.min_temp, y.max_temp, y.unwidened_min_temp)
        return bad
    rich = dict(comfort_temp_day_weekend=22., comfort_temp_night_weekend=20.5, holiday_comfort_day=17., holiday_comfort_night=16., holiday_dates=frozenset({day.date()}))
    modes = list(itertools.product((None, gone), ((), (1.5,), (1.5, 1.)))); n = bad = mut = null = 0
    keys = ("comfort_min_c", "comfort_night_c", "comfort_day_c", "comfort_max_c")
    many = [{k: v for k, v, on in zip(keys, vals, mask) if on} for vals in ((13., 14., 14., 15.), (16., 16.5, 17., 18.), (20., 21., 22., 24.), (24., 24., 24.5, 26.)) for mask in itertools.product((0, 1), repeat=4)]
    inverted = 0
    for sched, (state, widen) in itertools.product(({}, rich), modes):
        cfg = banded(dataclasses.replace(base, zones=tuple(many), **sched), state, widen); n += 2 * len(many)
        bad += moved(cfg); mut += moved(cfg, shifted=False)
        inverted += sum(z.min_temp > z.max_temp for z in solved(cfg, {})[0])
        for a in ({}, *tiles(cfg), ask, dict(comfort_temp_day_weekend=18.), dict(max_temp=22.)):
            got, c = solved(cfg, a); null += sum(fig(g) != fig(c) or any(getattr(g, t) != getattr(c, t) for t in TARGETS) for g, z in zip(got, many) if not z)
    print(f"H tile pairs that do not move every target by its degree with the floor still: {bad} of {n}; without zone_shift_c: {mut}")
    print(f"H groups without figures that differ from the house, 6 asks x 12 modes: {null}; floor over ceiling: {inverted}")
    # an ask on a house that is not away equals saving the same settings and solving again
    save = diff = 0
    for a in (dict(comfort_temp_day=19.), dict(min_temp=17.), dict(max_temp=22.), dict(comfort_temp_day_weekend=18.), dict(target_temp=20.), dict(holiday_comfort_day=15.), ask):
        for sched in ({}, rich):
            cfg = dataclasses.replace(base, zones=tuple(many), **sched); after = banded(dataclasses.replace(cfg, **a))
            for x, y in zip(solved(cfg, a)[0], solved(after, {})[0]):
                save += 1; diff += any(getattr(x, t) != getattr(y, t) for t in (*TARGETS, "min_temp", "max_temp"))
    print(f"H not away: an ask that differs from saving it and solving: {diff} of {save}")
    # inversions, review item ns-9
    for z, house_kw in ((dict(comfort_min_c=24.), dict(max_temp=23.)), (dict(comfort_max_c=18.), dict(min_temp=19.))):
        c = solved(dataclasses.replace(base, zones=(z,), **house_kw), {})[0][0]; print("H", z, house_kw, "-> floor", c.min_temp, "ceiling", c.max_temp, "day target", c.comfort_temp_day)
    # null: a house without groups gets today's asks and configuration
    plain = banded(Cfg()); assert tiles(plain) == [dict(v) for _, v in price_tiles.specs(plain, 6.0)[:2]]
    whatif.OVERRIDE_CONFIG_CASTS = real_casts
    print("H null, no groups: tile asks identical:", True)


if "override" in sys.argv:
    part_h(); sys.exit()
if "comfort" in sys.argv:
    part_f(); part_g(); sys.exit()
if "carry" not in sys.argv:
    part_a(); part_b(); part_c(); part_d()
part_e()
