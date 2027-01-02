"""Each house in every subset of the four repairs: what the joint shows that no member shows alone.  joint.py <house> ... [-v]
Trees without the Tibber repair ran on an account whose first home has the subscription, trees with it on one whose second has."""
import json, os, sys
from collections import Counter, defaultdict
H = os.environ["JOIN_OUT"] + "/h"
VERB = "-v" in sys.argv
SUB = ["main", "s", "l", "b", "sl", "sb", "lb", "slb"]


def t_of(x):
    return "t" if x == "main" else "t" + x


def load(tree, house, acc, n=""):
    p = f"{H}/{tree}__day-{house}__{acc}{n}.json"
    if not os.path.exists(p):
        return None
    d = json.load(open(p))
    if d["failed"]:
        print("  FAILED", p, d["failed"][-300:])
    return {(tag, k): v for tag, _, x in d["rows"] for k, v in x.items()}


def same(a, b):
    if isinstance(a, float) or isinstance(b, float):
        try:
            return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a)))
        except (TypeError, ValueError):
            return False
    return a == b


def diff(a, b, noise=frozenset()):
    miss = object()
    return {k: (a.get(k, "<absent>"), b.get(k, "<absent>")) for k in a.keys() | b.keys()
            if k[1] not in noise and not same(a.get(k, miss), b.get(k, miss))}


def names(d, n=14):
    c = Counter(k[1] for k in d)
    return ", ".join(f"{k} x{v}" for k, v in c.most_common(n)) + (f" ... {len(c)} leaves" if len(c) > n else "")


for house in [a for a in sys.argv[1:] if a != "-v"]:
    R = {x: load(x, house, "live") for x in SUB}
    T = {x: load(t_of(x), house, "none_live") for x in SUB}
    again, null = load("main", house, "live", "__2"), load("tslb", house, "live")
    print(f"=== {house}: {sum(v is not None for v in R.values())} of 8 without t, {sum(v is not None for v in T.values())} of 8 with t; {len(R['main'] or ())} values a run")
    noise = frozenset(k[1] for k in diff(R["main"], again)) if again and R["main"] else frozenset()
    print("  noise (main twice):", len(noise), ", ".join(sorted(noise))[:600])
    for x in SUB:
        if R[x] and T[x]:
            d = diff(R[x], T[x], noise)
            print(f"  {t_of(x)} on [none, live] against {x} on [live]: {len(d)} of {len(R[x])} values differ {names(d)}")
            if d and VERB:
                for k in sorted(d)[:12]: print("      ", k, str(d[k])[:200])
    if null and R["slb"]:
        d = diff(R["slb"], null, noise)
        print(f"  tslb on [live] against slb on [live]: {len(d)} differ {names(d)}")
    if not all(R.values()):
        continue
    M = R["main"]
    alone = {m: diff(M, R[m], noise) for m in "slb"}
    for m in "slb":
        print(f"  {m} alone changes {len(alone[m])} values of main: {names(alone[m])}")
    J = diff(M, R["slb"], noise)
    asalone, emergent, mixed, undone = 0, {}, {}, {}
    for k in {*J, *alone["s"], *alone["l"], *alone["b"]}:
        who = [m for m in "slb" if k in alone[m]]
        v = R["slb"].get(k, "<absent>")
        if not who:
            emergent[k] = v
        elif any(same(R[m].get(k, "<absent>"), v) for m in who):
            asalone += 1
        elif k not in J:
            undone[k] = ("".join(who), [R[m].get(k, "<absent>") for m in who], v)
        else:
            mixed[k] = ("".join(who), [R[m].get(k, "<absent>") for m in who], v)
    print(f"  joint slb: {len(J)} values differ from main; {asalone} are exactly one member's own; {len(emergent)} change only in the joint, {len(mixed)} have a value no member gives alone, {len(undone)} are back at main's")
    # does a pair already explain the value?
    for label, group in (("only in the joint", emergent), ("value of no member alone", mixed), ("back at main's", undone)):
        by = Counter()
        for k in group:
            v = R["slb"].get(k, "<absent>")
            by["=" + ",".join(p for p in ("sl", "sb", "lb") if same(R[p].get(k, "<absent>"), v)) or "none"] += 1
        print(f"    {label}: equal to the pair {dict(by)}: {names(group, 24)}")
    steps = [t for t in dict.fromkeys(k[0] for k in M)]
    print("  the block (1 held, r let go, . not pressed), per step: tree by tree", " ".join(SUB))
    for t in steps:
        if (t, ".block.on") not in M:
            continue
        def sign(r):
            return "?" if r is None else "." if not r.get((t, ".block.on")) else "r" if r.get((t, ".block.held_off.space")) else "1"
        def num(r, k, n=2):
            v = None if r is None else r.get((t, k))
            return "-" if v is None else f"{v:.{n}f}" if isinstance(v, float) else str(v)
        print(f"    {t[:34]:34s} {''.join(sign(R[x]) for x in SUB)} | t {''.join(sign(T[x]) for x in SUB)} | plan kWh " + " ".join(num(R[x], ".payload.space_plan.total_energy_kwh", 1) for x in SUB)
              + " | slab " + " ".join(num(R[x], ".state.slab_temperature", 1) for x in SUB) + " | errors " + ",".join(str(R[x].get((t, ".errors"))) for x in ("main", "slb")))
    for a, b in (("10 disk before the restart", "12 disk after the parked boot"), ("18 disk before the second restart", "19 disk after the second parked boot")):
        groups = defaultdict(list)
        for side, runs in (("", R), ("t", T)):
            for x in SUB:
                r = runs[x]
                if r is None: continue
                was = {k[1]: v for k, v in r.items() if k[0] == a}; now = {k[1]: v for k, v in r.items() if k[0] == b}
                name = lambda k: k.split(".")[1].split("_e1_")[-1]
                gone = Counter(name(k) for k in was if k not in now and ".draw." not in k)
                chg = Counter(name(k) for k in was if k in now and not same(was[k], now[k]))
                groups[(str(dict(gone)), str(dict(chg)))].append(side + x if side + x != "tmain" else "t")
        for (g, c), who in groups.items():
            print(f"    {a[:2]}->{b[:2]} {' '.join(who)}: lost {g} changed {c}")
