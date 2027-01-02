"""The reviewer's own true and bad rooms: two rooms (the sensor's and the rest), 1-D layers of gypsum, wood floor and brick instead of lumps,
surfaces that exchange radiation, an emitter of any convective share, sensors that round, report late or on change, a stove in the sensor's room.
Everything per m2 of floor, one-minute steps, all houses in one vector. Judged by the design's own room_trust.py, unchanged."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import sys
import numpy as np
import room_trust as T
S = 60.0


def sim(K, n=40, days=21, seed=1, t_out=0.0, sub=3):
    names = list(K); N = n * len(names); rng = np.random.default_rng(seed)
    def par(key, default):
        out = np.zeros(N)
        for i, k in enumerate(names):
            v = K[k].get(key, default)
            out[i * n:(i + 1) * n] = rng.uniform(*v, n) if isinstance(v, tuple) else v
        return out
    ua, vent, heavy, conv = par("ua", (.5, 2.0)), par("vent", (.15, .4)), par("heavy", (0., 1.)), par("conv", (.6, .85))
    lag, hc, share, a, door = par("lag", (8 / 60, 15 / 60)) * 3600, par("hc", (2.3, 3.2)), par("share", 1.0), par("a", (.2, .5)), par("door", (1., 5.))
    near, slag, quant, rep, change = par("near", 0.0), par("slag", (4 / 60, 12 / 60)) * 3600, par("quant", .1), par("report", 0.0), par("change", 0.0)
    noise, stove, stove_sync, airing, sunny, furn, levels = par("noise", .03), par("stove", 0.0), par("stove_sync", 0.0), par("airing", 0.0), par("sunny", 0.0), par("furn", (10., 20.)), par("levels", 0.0)
    depth = par("depth", (.4, 1.))
    wnd, nst, nsun = par("wnd", 0.0), par("nst", 0.0), par("nsun", 0.0)
    gyp, dhw = par("gyp", (11., 15.)) * 1e-3 * .75e6 / 1e3, par("dhw", 0.0)
    share = np.minimum(share, .97 / a); w = np.array([share, (1 - a * share) / (1 - a)])          # W/m2 of each room over the mean
    area_l, area_b = 3.5 * (1 - .7 * heavy), 3.5 * .7 * heavy; A_f = .75; tot = area_l + area_b + 1.0
    dxb = np.array([.01, .02, .03, .04]); cb = 1.5e6 * dxb / 1e3; gb = .6 / ((dxb[1:] + dxb[:-1]) / 2); dxw = .022 / 3; cw, gw = .8e6 * dxw / 1e3, .13 / dxw
    Ta = np.full((2, N), 21.); L = Ta - .4; F = Ta - .3; B = np.repeat((Ta - .5)[None], 4, 0); W = np.repeat((Ta - .5)[None], 3, 0); q = np.zeros(N)
    steps = days * 1440; r = Ta[0].copy(); shown = np.round(r, 1); since = rng.uniform(0, 3600, N)
    out_r = np.zeros((steps // sub, N), np.float32); out_kw = np.zeros_like(out_r); out_sun = np.zeros(steps // sub, np.float32); out_dhw = np.zeros((steps // sub, N), bool); out_air = np.zeros_like(out_r)
    drift = np.cumsum(rng.normal(0, 1.8, days)); drift -= np.linspace(drift[0], drift[-1], days); drift = np.clip(drift, -8, 8); sunday = rng.random(days)
    pr = np.cumsum(rng.normal(0, 1, (days, 24, N)), 1) * .25 + .5 * np.cos((np.arange(24) - 13) * np.pi / 6)[None, :, None] + rng.normal(0, .35, (days, 24, N)); rank = pr.argsort(1).argsort(1)
    st_h, st_on = rng.uniform(16.5, 20, (days, N)), rng.random((days, N)) < stove; air_h, air_on = rng.integers(6, 22, (days, 2, N)), rng.random((days, 2, N)) < airing / 2
    dh, don = rng.integers(0, 24, (days, 2, N)), rng.random((days, 2, N)) < dhw / 2
    share_on = rng.uniform(.4, .75, N); u = np.zeros(N); integ = np.zeros(N); dh_now = np.zeros(N, bool)
    for i in range(steps):
        d, m = divmod(i, 1440); hr = m / 60.; H = int(hr); To = t_out + drift[d] + 3 * np.cos((hr - 15) * np.pi / 12)
        if m % 60 < 1:
            mean = a * Ta[0] + (1 - a) * Ta[1]; integ = np.clip(integ + .02 * (21 - mean), -.5, .5)
            want = np.maximum(0, ua * (21 - To) - 3.0) * (1 + integ) * np.clip(1 + .8 * (21 - mean), 0, 2)
            on = rank[d, H] < 24 * share_on
            on = np.where(stove_sync > 0, ((hr + 24 - st_h[d]) % 24 < 4) & st_on[d] | (rank[d, H] < 24 * (share_on - .15)), on)
            lo = 1 - depth; hi = (1 - (1 - share_on) * lo) / share_on
            u = want * np.where(on, hi, lo) * (1 + levels * rng.uniform(-.2, .2, N)); dh_now = (don[d] & np.equal(dh[d], H)).any(0); u = np.where(dh_now, 0.0, u)
        sun = max(0., np.cos((hr - 12.5) * np.pi / 9)) * 350 * (sunday[d] > .4) if 8 < hr < 17 else 0.
        q += S / lag * (u - q); st = np.where(st_on[d] & (hr >= st_h[d]) & (hr < st_h[d] + 3), 5000.0 / (a * 130), 0.0)            # 5 kW into the sensor's room
        add = np.array([st, 0 * st]); qs = np.array([sunny * sun, .3 * sunny * sun])
        vn = ua * vent + ((air_on[d] & np.equal(air_h[d], H) & (hr % 1 < .2)).any(0)) * 15.0
        mrt = (area_l * L + area_b * B[0] + W[0]) / tot; rad = ((1 - conv) * q * w + .5 * add + .8 * qs) / tot
        flow = hc * (area_l * (L - Ta) + area_b * (B[0] - Ta) + (W[0] - Ta)) + 4 * A_f * (F - Ta)
        ex = door * (Ta[1] - Ta[0]); exch = np.array([ex, -ex * a / (1 - a)])
        dTa = flow + conv * q * w + .5 * add + .2 * qs + 3.0 + vn * (To - Ta) + exch
        fab = ua * (1 - vent) / tot
        dL = hc * (Ta - L) + 4.6 * (mrt - L) + rad + fab * (To - L)
        dB = np.zeros_like(B); dB[0] = hc * (Ta - B[0]) + 4.6 * (mrt - B[0]) + rad; fl = gb[:, None, None] * (B[:-1] - B[1:]); dB[:-1] -= fl; dB[1:] += fl; dB[3] += fab * (To - B[3])
        dW = np.zeros_like(W); dW[0] = hc * (Ta - W[0]) + 4.6 * (mrt - W[0]) + rad; fw = gw * (W[:-1] - W[1:]); dW[:-1] -= fw; dW[1:] += fw; dW[2] += fab * (To - W[2])
        F = F + S / (furn * 1e3) * 4 * A_f * (Ta - F); Ta = Ta + S / 6000. * dTa; L = L + S / (gyp * 1e3) * dL; B = B + S / (cb[:, None, None] * 1e3) * dB; W = W + S / (cw * 1e3) * dW
        r = r + S / slag * (.8 * Ta[0] + .2 * L[0] + near * q - wnd * (Ta[0] - To) + nst * (st > 0) + nsun * sun / 350. - r); since += S
        if i % sub > sub - 2:
            v = np.round((r + rng.normal(0, 1, N) * noise) / quant) * quant
            send = np.where(change > 0, (np.abs(r - shown) >= change) | (since >= 3600), since >= rep); shown = np.where(send, v, shown); since = np.where(send, 0., since)
            j = i // sub; out_r[j] = shown; out_kw[j] = u; out_sun[j] = sun; out_dhw[j] = dh_now; out_air[j] = Ta[0]
    return names, n, dict(read=out_r, kw=out_kw, sun=out_sun, dhw=out_dhw, air=out_air)


def judge(a):
    r, sun, kw, dh, ceiling, h = a
    t, starts, first, top, stood, days_on, log = T.Reading(), 0, None, None, False, 0.0, []
    for i in range(len(r)):
        t.see(None if dh[i] else T.Look(h, float(r[i]), float(kw[i]), bool(sun[i] <= 10)), ceiling); s = t.jump(); top = s if top is None else top if s is None else max(top, s)
        if t.misplaced and not stood:
            starts += 1; first = i * h / 24 if first is None else first; log.append(round(i * h / 24, 1))
        days_on += t.misplaced * h / 24; stood = t.misplaced
    return dict(starts=starts, first=first, top=top, on=days_on, end=stood, last=t.jump(), log=log)


def cut(o, j, cycle_min, off_min, scale, sub=3):
    c, off = cycle_min // sub, off_min // sub; m = (len(o["read"]) - off) // c * c; f = lambda a: a[off:off + m].reshape(-1, c)
    return f(o["read"][:, j])[:, -1], f(o["sun"])[:, -1], f(o["kw"][:, j]).mean(1) * scale, f(o["dhw"][:, j]).any(1)


def table(names, n, o, K, cycle, pool, sub=3, seed=7, show=True):
    rng = np.random.default_rng(seed); off = rng.integers(0, cycle // sub, len(names) * n) * sub; jobs = []
    for i, k in enumerate(names):
        for h in range(n):
            sc = K[k].get("scale", 1.0); sc = float(rng.uniform(*sc)) if isinstance(sc, tuple) else sc
            jobs.append((*cut(o, i * n + h, cycle, int(off[i * n + h]), sc, sub), K[k].get("ceiling", .14), cycle / 60.))
    got = pool.map(judge, jobs, chunksize=n); res = {}
    if show: print(f"cycle {cycle} min at any minute past the heat's step\nkind | warned of {n} | verdicts begun, all houses | jump p10 p50 max | first day p50 | judged", flush=True)
    for i, k in enumerate(names):
        v = res[k] = got[i * n:(i + 1) * n]; t = [x["top"] for x in v if x["top"] is not None]; f = [x["first"] for x in v if x["first"] is not None]
        if show: print(f"{k:46s} {sum(x['starts'] > 0 for x in v):3d} | {sum(x['starts'] for x in v):3d} | " + ("%.3f %.3f %.3f" % (*np.percentile(t, [10, 50]), max(t)) if t else "no evidence") + f" | {np.median(f) if f else float('nan'):.1f} | {len(t)}", flush=True)
    return res
