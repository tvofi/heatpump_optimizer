"""The judgement as it would run: the last N rises and N falls, asked at every step. Counts false alarms at ANY moment of
21 days, days to the first verdict, days to clear after a move (day 10). COMMAND: python3 stream.py <folder> [minutes] [limit]"""
import glob
import sys
import numpy as np
from events import mid

AREA, BIG, LEAST = 120.0, .2, 12


def rows(g, j, heat, minutes, span=24 / 60):
    """Each step: (day, 'rise' or 'fall', K per W/m2). Spans of about 24 min, a whole number of cycles; overlapping none."""
    c = minutes // 12; k = max(1, int(round(span * 60 / minutes))) * c
    m = len(g["read"]) // k * k; r = g["read"][k - 1:m:k, j]; x = g["water"][k - 1:m:k, j]; sun = g["sun"][k - 1:m:k, j]
    kw = g["kw"][:m, j].reshape(-1, k).mean(1) * 1000 / AREA; over = np.maximum(x - r, 0); per_day = 24 * 5 / k
    out, n = [], int(3 * per_day)
    for i in range(2, len(r)):
        lo = max(0, i - n + 1); q_mean = kw[lo:i + 1].mean()                # the mean heat of the last three days
        scale = 1.0 if heat else q_mean / max(1e-6, over[lo:i + 1].mean()); d = kw if heat else over
        dq = (d[i] - d[i - 1]) * scale
        if i >= per_day and max(sun[i - 2:i + 1]) <= 10 and abs(dq) > BIG * q_mean:
            out.append((i / per_day, dq > 0, (r[i] - 2 * r[i - 1] + r[i - 2]) / dq))
    return out


def verdicts(ev, limit, keep, clear=.85):
    """[(day, standing)] after every event, and the highest judged value."""
    a = {True: [], False: []}; on, out, top = False, [], -9.
    for day, up, v in ev:
        a[up] = (a[up] + [v])[-keep:]
        if min(len(a[True]), len(a[False])) >= LEAST:
            s = min(mid(a[True]), mid(a[False])); top = max(top, s); on = s > (limit * clear if on else limit)
        out.append((day, on))
    return out, top


if __name__ in ("__main__",):
    folder, minutes = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12; limit = float(sys.argv[3]) if len(sys.argv) > 3 else .07
    print(f"limit {limit}, cycle {minutes} min: houses ever warned of 40 | highest value at any moment, p50 and max | days to first verdict p50 p90 | at the end")
    for f in sorted(glob.glob(folder + "/*.npz")):
        g = np.load(f); g = {k: g[k] for k in g.files}; name = f.split("/")[-1][:-4].replace("_", " "); tank = "tank" in name
        for keep in (12, 24):
            fired, first, top, end, gone = 0, [], [], 0, []
            for j in range(g["read"].shape[1]):
                v, t = verdicts(rows(g, j, not tank, minutes), limit, keep); top.append(t); on = [d for d, s in v if s]
                fired += bool(on); first += on[:1]; end += bool(v and v[-1][1])
                if name.startswith("moved") and on and min(on) < 10:
                    gone.append(max(on) - 10)
            q = np.percentile(first, [50, 90]).round(1) if first else ["-", "-"]
            print(f"{name:26s} keep {keep:2d} {fired:3d} | {np.median(top):6.3f} {max(top):6.3f} | {q[0]} {q[1]} | {end}" + (f" | days to clear p50 {np.median(gone):.1f} max {max(gone):.1f}" if gone else ""), flush=True)
