"""houses.py <dir>: per house above v12: counts on four trees; for each wrong minute at new, the last write's age and whether a sweep is on."""
import contextlib, io, os, sys
os.chdir(sys.argv[1]); sys.argv = ["why.py", "brief"]
src = open("WORK/why.py").read()
with contextlib.redirect_stdout(io.StringIO()):
    exec(src)
WANT = [int(x) for x in os.environ.get("SEEDS", "").split()]
for tag in ("takes", "deaf"):
    D = {t: {h["seed"]: h for f in sorted(glob.glob(f"out/mix/{t}-{tag}-*.json")) for h in json.load(open(f))} for t in TREES}
    allw, oth = {"limit": 0, "sweep": 0, "other": 0}, []
    for s in sorted(D["v12"]):
        R = {t: read(D[t][s]) for t in D}
        if R["v12"] is None:
            continue
        h = D["new"][s]; b = R["new"]; ev = h["house"]["events"]
        cause = []
        for m in sorted(set(b["stand"]) | set(b["lack"]) | set(b["foreign"])):
            w = [f[0] for f in h["freqs"] if f[0] <= m]
            sw = any(e[0] == "sweep" and e[1] <= m < e[2] for e in ev)
            c = "limit" if w and m - w[-1] < 5 else "sweep" if sw else "other"
            allw[c] += 1; cause.append((m, c, m - w[-1] if w else None))
            if c == "other":
                oth.append((s, m))
        over = any(len(b[k]) > len(R["v12"][k]) for k in ("w", "stand", "lack", "foreign"))
        if over or s in WANT:
            n = lambda q: "/".join(str(len(q[k])) for k in ("w", "stand", "lack", "foreign"))
            print(tag, s, h["house"]["pump"], h["house"].get("late") if h["house"]["pump"] == "late" else "", " ".join(f"{t} {n(R[t])}" for t in R), "|", cause)
    print(tag, "wrong minutes at new by cause", allw, oth[:60])
