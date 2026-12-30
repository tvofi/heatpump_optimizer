import json, os, re, sys

cap = sys.argv[1]
b, h = (json.load(open(f"{cap}/{t}.json")) for t in ("main", "w"))
path = "tests/golden/claimed_drift.txt"
KEYS = ("baseline_cost", "predicted_savings", "deferred_energy_cost")


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, p + "/" + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, p + f"/{i}")
    else:
        yield p, x


def top(n, d):
    return {p[1:]: v for p, v in leaves(d[n]) if p[1:] in KEYS}


def figure(k, a, c):
    places = 3 if round(a, 3) != round(c, 3) else 6
    way = "up" if c > a else "down"
    return f"{k} {way} ({a:.{places}f} -> {c:.{places}f})"


def reason(n):
    moved = {p for p in set(dict(leaves(b[n]))) | set(dict(leaves(h[n])))
             if dict(leaves(b[n])).get(p, "<none>") != dict(leaves(h[n])).get(p, "<none>")}
    if not moved:
        raise SystemExit(f"{n}: claimed, nothing moved")
    if n == "config_flow":
        return ("the combi-store choice replaces the combi checkbox on the building page, "
                "and the find-setting options follow: R12-OWNER-COMBI-LAYERED")
    if n == "valve_storage_low_target":
        return ("the plan is re-solved (powers, set-points, temperature paths) and its money "
                "figures move with it; no value claimed, the solve is processor-dependent: "
                "R12-ONE-ENGINE exact-step engine")
    if n == "coord_two_zone":
        return ("sensor_advisor indoor-temperature spread_c down (8.14 -> 8.12) and the "
                "split_method texts: R12-ONE-ENGINE")
    if n.startswith("coord_"):
        return ("sensor_advisor ranks the system-water sensor first (spread_c 0.0 -> 14.99; "
                "indoor stays 5.46) and the split_method texts move: R12-ONE-ENGINE")
    before, after = top(n, b), top(n, h)
    parts = [figure(k, before[k], after[k]) for k in KEYS
             if k in before and before[k] != after[k]]
    if n == "fuse_guard":
        parts.append("dhw_floor_breach_c 0.419 appears")
    return ", ".join(parts) + "; plan re-solved: R12-ONE-ENGINE exact-step engine"


out, done = [], []
for line in open(path).read().split("\n"):
    m = re.match(r"^([a-z0-9_]+)  # ", line)
    if m:
        done.append(m.group(1))
        line = f"{m.group(1)}  # {reason(m.group(1))}"
    out.append(line)
open(path, "w").write("\n".join(out))
print(len(done), "claims rewritten")
