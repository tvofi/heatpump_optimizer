"""rand_cmp.py <one.jsonl> <two.jsonl>: what two trees wrote on the same random runs (rand_leg.py), the first as the reference.

``off``: a minute whose plan step asks for one single duty while the pump, switched on, reads the other in its mode entity. Oracle: the plan's array, the
mode entity and the 20 Hz per kW map; nothing of the arbiter's.
"""
import collections, json, sys
KW = {"idle": (0, 0), "min-cold-tank": (1, 0), "partial": (2.5, 0), "full": (4, 0), "dhw-only": (0, 2), "both": (2.5, 2)}


def step(row, m):
    """What is asked for in minute ``m``, kW: the plan's step, a run the full tank refuses left out; in a sweep the sweep's own."""
    p, (power, dhw, _) = row["p"], row["steps"][m]
    if special(p, m) == "sweep" and power == 3.0:
        return 3.0, 0
    s, d = KW[(p["before"] if m < p["at"] else p["after"])[m // 15]]
    return s, (0 if p["tank"] == 48 else d)


def off(row, m):
    (s, d), mode = step(row, m), row["mode"][m]
    if (s > 0) == (d > 0) or mode not in ("DHW", "Heating") or row["sup"][m] != "on":
        return False
    return mode != ("Heating" if s > 0 else "DHW")


def special(p, m):
    """A minute some order other than the plan's step governs: a boost, a sweep or a disinfection (to an hour's fifteen after it)."""
    spans = [p["cycle_duty"], p["sweep"], p["boost"] and [p["boost"][1], p["boost"][1] + p["boost"][2]]]
    return next((n for n, s in zip(("disinfection", "sweep", "boost"), spans) if s and s[0] <= m < s[1]), "")


def wrong(row, m):
    """The step's own frequency stands or is written while the pump is in the other duty."""
    return off(row, m) and abs(20 * sum(step(row, m)) - row["freq"][m]) < 1


def stats(rows):
    c = collections.Counter()
    for r in rows:
        p = r["p"]
        for m, v in r["writes"]:
            c["writes"] += 1
            if off(r, m):
                c["writes while off"] += 1
                if abs(v - 20 * sum(step(r, m))) < 1:
                    c["WRONG writes" + (" in a " + special(p, m) if special(p, m) else "")] += 1
        for m in range(p["minutes"]):
            s, d = step(r, m)
            if r["mode"][m] in ("DHW", "Heating") and s + d > 0 and r["sup"][m] == "on":
                c["minutes asked"] += 1
                if off(r, m):
                    c["minutes off"] += 1
                    c["minutes off with the step's Hz"] += wrong(r, m)
                    c["minutes off, view shows the step's Hz"] += bool(r["view"][m]) and abs(r["view"][m] - 20 * (s + d)) < 1
                elif not special(p, m):
                    c["minutes served, another Hz stands"] += abs(r["freq"][m] - min(100, 20 * (s + d))) >= 1
    return c


def main(one, two):
    a, b = ([json.loads(x) for x in open(f) if x.startswith("{")] for f in (one, two))
    a, b = ({r["p"]["seed"]: r for r in rows} for rows in (a, b))
    seeds = sorted(set(a) & set(b))
    sa, sb = stats([a[s] for s in seeds]), stats([b[s] for s in seeds])
    print(f"{len(seeds)} runs on both")
    for key in sorted(set(sa) | set(sb)):
        print(f"  {key:45} {sa[key]:7} {sb[key]:7}")
    still = [s for s in seeds if not a[s]["p"]["moving"]]  # on the moving clock a leg of whole minutes ends a minute either way
    quiet = [s for s in still if not any(off(a[s], m) or off(b[s], m) for m in range(a[s]["p"]["minutes"]))]
    differ = [s for s in quiet if a[s]["writes"] != b[s]["writes"]]
    print(f"runs on a still clock: {len(still)}")
    print(f"NULL runs with no minute off: {len(quiet)}, of them with a different write: {len(differ)} {differ[:10]}")
    views = [s for s in quiet if a[s]["view"] != b[s]["view"]]
    print(f"NULL ... with a different published value: {len(views)} {views[:10]}")
    rest = [s for s in still if a[s]["others"] != b[s]["others"]]
    print(f"NULL every run on a still clock: a different write of any other entity: {len(rest)} {rest[:10]}")
    print("seeds still wrong in the second:", [s for s in seeds if any(off(b[s], m) and abs(v - 20 * sum(step(b[s], m))) < 1 for m, v in b[s]["writes"])][:40])
    worse = []
    for s in seeds:
        gone = [m for m in range(a[s]["p"]["minutes"]) if not off(a[s], m) and not special(a[s]["p"], m) and a[s]["freq"][m] != b[s]["freq"][m]
                and sum(step(a[s], m)) > 0 and abs(a[s]["freq"][m] - min(100, 20 * sum(step(a[s], m)))) < 1]
        if gone:
            worse.append((s, len(gone), gone[0]))
    print(f"minutes served at the step's Hz in the first and not in the second: {sum(n for _, n, _ in worse)} in {len(worse)} runs", worse[:25])


main(*sys.argv[1:3])
