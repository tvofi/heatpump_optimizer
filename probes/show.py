"""Show one table JSON (1 arg + slots), or the difference of two (2 args: base head [slot...])."""
import json
import sys


def cut(v, n=90):
    s = str(v)
    return s if len(s) <= n else s[:n] + "..."


def one(path, only):
    t = json.load(open(path))
    print("live problems", t["live"]["problems"])
    who = {}
    for r in t["live"]["reads"]:
        who.setdefault(r[0], set()).add(r[1])
    for k in sorted(who):
        if not only or k in only:
            print("  read live by", k, sorted(who[k]))
    for k, v in t.items():
        if k in ("live",) or (only and k.split("|")[0] not in only):
            continue
        if "raised" in v:
            print(k, "RAISED", v["raised"])
            continue
        print(k, "| problems", v["problems"], "| notices", v["notices"], "| frozen", v["frozen"])
        print("    reads", [cut(r, 130) for r in v["reads"]])
        for part in ("given", "state", "data"):
            print(f"    {part}: {len(v[part])}", "; ".join(f"{f}: {cut(x[0], 40)} -> {cut(x[1], 40)}" for f, x in list(v[part].items())[:14]))


def two(a, b, only):
    a, b = json.load(open(a)), json.load(open(b))
    la, lb = a["live"], b["live"]
    for part in ("given", "state", "data"):
        d = {f: (la[part].get(f), lb[part].get(f)) for f in sorted(set(la[part]) | set(lb[part])) if la[part].get(f) != lb[part].get(f)}
        print(f"every sensor live, {part}: {len(d)} fields differ", {k: (cut(v[0], 50), cut(v[1], 50)) for k, v in list(d.items())[:20]})
    wa, wb = ({(r[0], r[1]) for r in x["reads"]} for x in (la, lb))
    print("who reads, only at the base:", sorted(wa - wb))
    print("who reads, only at the head:", sorted(wb - wa))
    same = []
    for k in a:
        if k in ("live",) or (only and k.split("|")[0] not in only):
            continue
        x, y = a[k], b.get(k)
        if y is None:
            print(k, "only in the first")
            continue
        if x == y:
            same.append(k)
            continue
        if "raised" in x or "raised" in y:
            print(k, "RAISED", x.get("raised"), "/", y.get("raised"))
            continue
        lines = []
        for f in ("problems", "notices", "frozen"):
            if x[f] != y[f]:
                lines.append(f"{f}: {x[f]} => {y[f]}")
        ra, rb = ({tuple(map(str, r)) for r in z["reads"]} for z in (x, y))
        if ra != rb:
            lines.append(f"reads only base {[cut(r, 120) for r in sorted(ra - rb)][:4]}; only head {[cut(r, 120) for r in sorted(rb - ra)][:4]}")
        for part in ("given", "state", "data"):
            fs = sorted(set(x[part]) | set(y[part]))
            d = [(f, x[part].get(f), y[part].get(f)) for f in fs if x[part].get(f) != y[part].get(f)]
            if d:
                lines.append(f"{part} ({len(d)}): " + "; ".join(
                    f"{f}: base {cut(p[1], 46) if p else 'as live'} / head {cut(q[1], 46) if q else 'as live'}" for f, p, q in d[:12]))
        print(k)
        for line in lines:
            print("    " + line)
    print("the same at both ends:", len(same), "of", len([k for k in a if k != "live"]))


if __name__ == "__main__":
    paths = [x for x in sys.argv[1:] if x.endswith(".json")]
    only = [x for x in sys.argv[1:] if not x.endswith(".json")]
    one(paths[0], only) if len(paths) < 2 else two(paths[0], paths[1], only)
