"""Round 5: the 65 wood tank cases, and installs 974 and 978 solve by solve.
python3 proto/wood.py play ROWS K/N OUT [ROW] : from the repository root. ROWS as in loop.py.   python3 proto/wood.py tally OUTS
ROW plays one row alone, by the start of its name. Install 974 is the review's case: its numbers come with the plan's emitters, not a real house's.
Rules: today, part1 (the stop begins at the top), early (0.2 K under it, round 4's form). The tank line is buffer_max_temp less 3 K for every one.
The cases: the 52 summer rows with a wood tank that Part 1 changes. Each gives one start, valve and emitter strength in turn, every fourth a second one."""
import sys, json, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NAMED = [("install 974", False, 50.0, False), ("install 978", True, 50.0, None)]    # row, four-way, start tank, emitters as a real house has
RULES = ("today", "part1", "early")

def cases(rows):
    import loop as L
    keep = []
    for kind, name, w in rows:
        if not isinstance(w, dict) or L.why_not(w["config"]) or not w["climate"].startswith("summer"): continue
        p = L.TM.ThermalParameters.from_config(w["config"])
        if p.wood_tank_configured and not p.combi_tank_active: keep.append((f"{kind} {name}", w))
    out = []
    for q, (row, w) in enumerate(keep):
        four, tank, real = bool(q % 2), (50.0, 65.0)[q // 2 % 2], bool(q // 4 % 2)
        for r, f, t, e in NAMED:
            if row.startswith(r + " "): four, tank, real = f, t, real if e is None else e
        out.append((row, w, four, tank, real))
        if q % 4 == 0: out.append((row, w, not four, 115.0 - tank, not real))
    return out

def play(path, part, dest, only=""):
    import loop as L
    k, n = map(int, part.split("/")); todo = [(c, RULES) for c in cases(json.load(open(path)))]
    for r, f, t, e in NAMED:
        for c in [c for c in cases(json.load(open(path))) if c[0].startswith(r + " ") and c[2] == f and c[3] == t]:
            todo += [(c, tuple(f"{x}@{v}" for x in RULES)) for v in range(1, 7)]
    todo = [x for x in todo if x[0][0].startswith(only)]
    with open(dest, "w") as out:
        for (row, w, four, tank, real), rules in todo[k::n]:
            for rule in rules:
                try: got = L.play(row, w, rule, four, real, 1 + four, tank)
                except Exception as e: got = dict(rule=rule, four=four, tank=tank, error=f"{type(e).__name__}: {e}"[:200])
                out.write(json.dumps(dict(row=row, climate=w["climate"], **got)) + "\n"); out.flush()

def tally(files):
    D = collections.defaultdict(dict); bad = 0
    for f in files:
        for l in open(f):
            d = json.loads(l); bad += "error" in d
            if "error" not in d: r, _, v = d["rule"].partition("@"); D[d["row"], d["four"], d["tank"], v][r] = d
    one = {k: v for k, v in D.items() if not k[3]}
    print(f"cases {len(one)}, rows {len({k[0] for k in one})}, errors {bad}")
    for rule in RULES[1:]:
        c = collections.Counter()
        for k, v in sorted(one.items()):
            a, b = v["today"], v[rule]; g = b["number"] - a["number"]; tol = max(0.02, 0.001 * abs(a["number"]))
            w = "worse" if g > tol else "better" if g < -tol else "same"; c[w] += 1
            c["more hot water missed"] += b["missed"] > a["missed"] + 0.05; c["longer under the minimum"] += b["under"] > a["under"] + 1e-9
            c["peak higher by over 0.05 K"] += b["peak"] > a["peak"] + 0.05; c["stop acts"] += b["still"] > a["still"] + 0.01
            if g > 0.005: print(f"  {rule}: {k[0][:60]} {'4' if k[1] else '3'}-way tank {k[2]:.0f}: +{g:.3f} ({w}), today {a['number']:.3f}")
        print(rule, dict(c), "pump starts a day, most:", max(v[rule]["starts"] for v in one.values()), "heat pump starts against today:", sum(v[rule]["hp"] - v["today"]["hp"] for v in one.values()))
    for r, *_ in NAMED:
        for rule in RULES:
            g = sorted((k[3], v[rule]["number"], v[rule]["number"] - v["today"]["number"], v[rule]["kept"]) for k, v in D.items() if k[3] and k[0].startswith(r + " "))
            print(r, rule, "| number", " ".join(f"{x[1]:.3f}" for x in g), "| against today, same solve", " ".join(f"{x[2]:+.3f}" for x in g), "| hottest tank at the end", f"{max(x[3] for x in g):.0f}")

if __name__ == "__main__":
    play(*sys.argv[2:6]) if sys.argv[1] == "play" else tally(sys.argv[2:])
