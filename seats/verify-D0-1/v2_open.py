"""Verifier's open-loop race. METRIC gap = production's ranking score of the shipped plan minus the arm's, SEK-equivalent, same inputs.
RUN  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D0-1/v2_open.py {71|72|74|02}   (root of the tree under test)
71: cont = continuation beside production's starts; redescend = same extra descents, no smoothing (control); single zone = null.
72: cap 3, 4, 99 at start price 0.1 (clamped default), 0.5, 1.5.   74: hinge, polish, both; price 15 (shipped 45/3) and 25; price 0 = null.
02: six starts of the verifier's own on 40 cells drawn with seed 99. dE = bill difference (plus = arm cheaper)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2common as v, arms
import numpy as np
W = ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate", "flat")


def race(tag, mk, table, agg):
    opt, inp = mk(); base = opt.optimize(inputs=inp); b, e = v.score(base), float(base.predicted_cost)
    out = []
    for name, arm in table.items():
        opt, inp = mk()
        with arm():
            r = opt.optimize(inputs=inp)
        g = b - v.score(r); agg.setdefault((name, "flat" if "flat" in tag else "priced"), []).append(g)
        out.append(f"{name}={g:+.4f}(dE {e - float(r.predicted_cost):+.3f}, room {float(np.mean(r.room_temp_trajectory)) - float(np.mean(base.room_temp_trajectory)):+.3f})")
    print("CELL", tag, f"base={b:.3f}", *out, flush=True)


def main(which, shard):
    agg, cells = {}, []
    if which == "71":
        t = {"cont": arms.cont(), "replace": arms.cont(keep=False), "redescend": arms.cont(0.0)}
        cells = [(f"{p}/{x}/{pl}/two={z}", (lambda p=p, x=x, pl=pl, z=z: v.house(p, x, z, True, pl)), t)
                 for p in W for x, pl, z in (("winter_cold", "plain", True), ("winter_mild", "plain", True), ("winter_cold", "buf750", True), ("winter_cold", "plain", False))]
    if which == "72":
        t = {"cap3": arms.cap(3), "cap4": arms.cap(4), "cap99": arms.cap(99)}
        for p in W:
            for pl in ("plain", "buf750"):
                for cyc in (0.0, 0.5, 1.5):
                    cells.append((f"{p}/{pl}/start={cyc or 0.1}", (lambda p=p, pl=pl, cyc=cyc: v.house(p, "winter_cold", True, False, pl, opt=dict(clamp_planned_levels=True, cycling_cost=cyc))), t))
    if which == "74":
        t = {"hinge": arms.hinge(1, 0), "polish": arms.hinge(0, 1), "both": arms.hinge(1, 1)}
        for pk in (25.0, 15.0, 0.0):
            for p in W:
                for d in (False, True):
                    cells.append((f"{p}/dhw={d}/peak={pk}", (lambda p=p, d=d, pk=pk: v.house(p, "winter_cold", True, d, "plain", opt=dict(peak_price_per_kw=pk, peak_threshold_kw=5.0, baseline_load_kw=1.5))), t))
    if which == "02":
        rng = np.random.default_rng(99)
        seen = set()
        while len(seen) < 40:
            seen.add((str(rng.choice(W + ("summer_typical", "shoulder"))), str(rng.choice(["winter_cold", "winter_mild"])), bool(rng.random() < .5), bool(rng.random() < .5), str(rng.choice(["plain", "buf200", "buf750"]))))
        for p, x, z, d, pl in sorted(seen):
            mk = (lambda p=p, x=x, z=z, d=d, pl=pl: v.house(p, x, z, d, pl))
            cells.append((f"{p}/{x}/two={z}/dhw={d}/{pl}", mk, {"starts": arms.more_starts(mk()[1].forecast.prices)}))
    i, m = map(int, shard.split("/"))
    for tag, mk, t in cells[i::m]:
        try:
            if which == "74":
                sub = {}; race(tag, mk, t, sub)
                for (n, k), g in sub.items(): agg.setdefault((n + "@" + tag.split("peak=")[1], k), []).extend(g)
            elif which == "72":
                sub = {}; race(tag, mk, t, sub)
                for (n, k), g in sub.items(): agg.setdefault((n + "@" + tag.split("start=")[1], k), []).extend(g)
            elif which == "71":
                sub = {}; race(tag, mk, t, sub)
                for (n, k), g in sub.items(): agg.setdefault((n + "@two=" + tag.split("two=")[1], k), []).extend(g)
            else:
                race(tag, mk, t, agg)
        except Exception as err:
            print("ERROR", tag, repr(err)[:200], flush=True)
    for (n, k), g in sorted(agg.items()):
        print(f"RESULT gap[{n},{k}] mean={np.mean(g):.4f} max={max(g):.4f} min={min(g):.4f} n={len(g)} over0.1={sum(x > .1 for x in g)} SEK")
    v.tail()


main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "0/1")
