"""The true rooms: air, surface and mass nodes (ISO 13790's couplings), an emitter with its own water, and a sensor that reads
the room plus a share `near` of the emitter's excess. Vectorised over houses, 2-minute steps. Nothing of the product in it."""
import numpy as np

DT = 1 / 30.0  # h
AREA = 120.0


def house(n, rng, ua=(0.5, 2.5), mass=(50, 260), emitter="radiator", **fixed):
    """`ua` W/m2K of floor, `mass` kJ/m2K of floor: 50 is a bare timber house, 110 ISO's light, 260 its heavy."""
    h = dict(ua=rng.uniform(*ua, n), mass=rng.uniform(*mass, n), vent=rng.uniform(.15, .4, n), emitter=np.full(n, emitter),
             near=np.zeros(n), lag=rng.uniform(5, 15, n) / 60, quant=np.full(n, .1), noise=np.full(n, .03),
             control=np.full(n, "blocks"), tank=np.zeros(n, bool), sunny=np.zeros(n), stove=np.zeros(n), airing=np.zeros(n),
             boost=np.zeros(n), seed=rng.integers(1 << 30), synced=np.zeros(n, bool), air=np.full(n, 10.0))
    for k, v in fixed.items():
        h[k] = np.broadcast_to(np.asarray(v), (n,)).copy()
    return h


def run(h, days=21, t_out=0.0, move_day=None, near_after=0.0):
    n = len(h["ua"]); rng = np.random.default_rng(h["seed"][0] if np.ndim(h["seed"]) else h["seed"]); steps = int(days * 24 / DT)
    kw = AREA / 1000
    ua = h["ua"] * kw; va, vs = ua * h["vent"], ua * (1 - h["vent"])
    gas, gsm = 15.5 * kw, 22.8 * kw
    ca = h["air"] / 3600 * AREA; cs = .15 * h["mass"] / 3600 * AREA; cm = .85 * h["mass"] / 3600 * AREA
    kind = h["emitter"]; fan, floor = np.equal(kind, "fan"), np.equal(kind, "floor")
    conv = np.select([fan, floor], [1.0, .4], .6)
    lag_e = np.select([fan, floor], [3 / 60, 3.0], 12 / 60)         # h, the emitter's own mass
    bend = np.where(fan | floor, 1.0, 1.3)
    design = ua * 36 * 1.3                                           # kW at 21 in, -15 out, 30 % spare
    excess = np.select([fan, floor], [20.0, 9.0], 28.0)              # K at design
    Ta = np.full(n, 20.5); Ts = Ta - .3; Tm = Ta - .5; E = np.zeros(n); tank = np.full(n, 10.0); r = Ta.copy()
    sun_day = rng.random((days, n)); temp_day = np.cumsum(rng.normal(0, 1.8, days)); temp_day -= temp_day.mean()
    price = np.argsort(np.argsort(rng.random((days, 24, n)) + .35 * np.cos((np.arange(24) - 14) * np.pi / 12)[None, :, None], axis=1), axis=1)
    air_h = rng.integers(6, 22, (days, 2, n)); stove_h = rng.uniform(16, 21, (days, n)); stove_on = rng.random((days, n)) < h["stove"]
    air_on = rng.random((days, 2, n)) < (h["airing"] / 2); boost_on = rng.random((days, n)) < h["boost"]
    on = np.zeros(n); u = np.zeros(n)
    out = {k: np.zeros((steps, n), np.float32) for k in ("read", "air", "water", "heat", "kw", "sun", "out")}
    near = h["near"].copy(); blocks_, onoff_ = np.equal(h["control"], "blocks"), np.equal(h["control"], "onoff"); cycle_ = np.equal(h["control"], "cycle")
    for i in range(steps):
        t = i * DT; d = int(t // 24); hr = t % 24; H = int(hr)
        if move_day is not None and d >= move_day:
            near[:] = near_after
        To = t_out + temp_day[d] + 3 * np.cos((hr - 15) * np.pi / 12)
        sun = h["sunny"] * AREA * np.maximum(0, np.cos((hr - 12.5) * np.pi / 9)) * (sun_day[d] > .4) / 1000 if 8 < hr < 17 else np.zeros(n)
        stove = np.where(stove_on[d] & (hr >= stove_h[d]) & (hr < stove_h[d] + 3), 4.0, 0)
        airing = ((air_on[d] & np.equal(H, air_h[d]) & (hr % 1 < .25)).any(0)) * 1.5 * kw * 12
        if i % 15 < 1:                                               # the control, each half hour: the share of the full excess
            base = np.clip((ua * (21 - To) - .4) / design + .25 * (21 - r), 0, 1)
            blocks = (price[d, H] < 24 * np.minimum(1, base * 1.6)) * np.minimum(1, np.maximum(base * 1.1, 1 / 1.6))
            on = np.where(r < 20.7, 1.0, np.where(r > 21.3, 0.0, on))
            u = np.select([blocks_, onoff_], [blocks, on * .9], base)
            # the worst habits: the disturbance falls with the heat, each day
            u = np.where(h["synced"] & (h["airing"] > 0), ((np.abs(air_h[d, 0] + 1.2 - hr) < 1) | (hr < 5)) * np.minimum(1, base * 1.9), u)
            u = np.where(h["synced"] & (h["stove"] > 0), ((hr >= stove_h[d]) & (hr < stove_h[d] + 3)) * .9 + (hr < 5) * base, u)
            u = np.where(h["synced"] & (h["sunny"] > 0), ((hr >= 9) & (hr < 15)) * np.minimum(1, base * 2.2), u)
            u = np.where(boost_on[d] & (17 <= hr < 20), 1.0, u)
        if cycle_.any():                                             # a pump that runs 45-minute cycles, on for the share it needs
            base = np.clip((ua * (21 - To) - .4) / design + .25 * (21 - r), 0, 1)
            u = np.where(cycle_, ((t * 60 / 45 + np.arange(n) / n) % 1 < base) * 1.0, u)
        want = u ** (1 / bend) * excess
        tank = np.where(h["tank"], tank + DT / 1.5 * (want - tank), want)   # a buffer smooths it over 1.5 h
        E = E + DT / lag_e * (tank - E)
        q = design * np.maximum(E, 0) ** bend / excess ** bend
        dTs = (gas * (Ta - Ts) + gsm * (Tm - Ts) + (1 - conv) * q + .7 * sun + .4 * stove + .2) / cs
        dTm = (gsm * (Ts - Tm) + vs * (To - Tm)) / cm
        for _ in range(6):                                           # the air node is fast
            Ta = Ta + DT / 6 * (gas * (Ts - Ta) + (va + airing) * (To - Ta) + conv * q + .3 * sun + .6 * stove + .2) / ca
        Ts = Ts + DT * dTs; Tm = Tm + DT * dTm
        r = r + DT / h["lag"] * (Ta + near * E - r)
        out["air"][i] = Ta; out["water"][i] = Ta + E; out["heat"][i] = q; out["kw"][i] = u * design; out["out"][i] = To
        out["sun"][i] = sun * 1000 / AREA * 10
        out["read"][i] = np.round((r + rng.normal(0, 1, n) * h["noise"]) / h["quant"]) * h["quant"]
    return out


def cycles(out, minutes):
    """What a cycle reads: the instant's temperatures and the interval's mean power."""
    k = int(round(minutes / 60 / DT)); g = {n: v[k - 1::k] for n, v in out.items()}
    m = (len(out["kw"]) // k) * k
    g["kw"] = out["kw"][:m].reshape(-1, k, out["kw"].shape[1]).mean(1)
    return g
