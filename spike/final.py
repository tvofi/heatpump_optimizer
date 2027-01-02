"""The proposed module itself (room_trust.py beside this file) over every simulated house, asked at every moment of 21 days.
COMMAND: python3 final.py <folder> [cycle minutes, of 12] [minutes off the clock]"""
import glob
import sys
import numpy as np
import room_trust as T

cycle = (int(sys.argv[2]) if len(sys.argv) > 2 else 24) // 12; off = (int(sys.argv[3]) if len(sys.argv) > 3 else 12) // 12


def judge(g, j, tank, ceiling, area=1.0):
    """(day, standing) at every cycle, and the highest jump judged."""
    m = (len(g["read"]) - off) // cycle * cycle; cut = lambda a: a[off:off + m].reshape(-1, cycle)
    r, sun, w = (cut(g[k][:, j])[:, -1] for k in ("read", "sun", "water")); kw = cut(g["kw"][:, j]).mean(1) * 1000 / 120
    t, out, top, over, hours = T.Reading(), [], None, 1.0, cycle / 5
    for i in range(len(r)):
        heat = float(kw[i])
        if tank:                                       # the water's excess at the mean heat's scale, both over three days
            x = max(0.0, float(w[i] - r[i])); lo = max(0, i - int(72 / hours)); over = max(1e-6, float(np.maximum(w[lo:i + 1] - r[lo:i + 1], 0).mean())); heat = x * float(kw[lo:i + 1].mean()) / over
        t.see(T.Look(hours, float(r[i]), heat * area, bool(sun[i] <= 10), tank), ceiling); s = t.jump()
        top = s if top is None else top if s is None else max(top, s); out.append((i * hours / 24, t.misplaced))
    return out, top


if __name__ in ("__main__",):
    print(f"cycle {12 * cycle} min, {12 * off} min off the clock the heat steps at; ceiling {T.CEILING} (fan coils {T.CEILING_AIR})")
    print("kind of house (40 each)     warned | highest jump p10 p50 max | days to the first verdict p50 p90 | warned if the floor area is entered 15 %, 30 % too small | no evidence")
    for f in sorted(glob.glob(sys.argv[1] + "/*.npz")):
        g = np.load(f); g = {k: g[k] for k in g.files}; name = f.split("/")[-1][:-4].replace("_", " "); lim = T.CEILING_AIR if name.startswith("fan") else T.CEILING
        top, first, gone, none = [], [], [], 0
        for j in range(40):
            v, t = judge(g, j, "tank" in name, lim); on = [d for d, s in v if s]; first += on[:1]
            if t is None: none += 1
            else: top.append(t)
            if name.startswith("moved") and on and min(on) < 10: gone.append(max(on) - 10)
        good = not name.startswith(("bad", "moved")) and " bad " not in name
        wide = [sum(t * x > lim for t in top) for x in (1.15, 1.3)] if good else ["", ""]
        q = np.percentile(first, [50, 90]).round(1) if first else ("-", "-"); p = np.percentile(top, [10, 50, 100]).round(3) if top else ("-", "-", "-")
        print(f"{name:28s} {len(first):3d} | {p[0]} {p[1]} {p[2]} | {q[0]} {q[1]} | {wide[0]} {wide[1]} | {none}" + (f" | days to clear p50 {np.median(gone):.1f} max {max(gone):.1f}" if gone else ""), flush=True)
