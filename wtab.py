"""wtab.py FILE.jsonl..: one degree more, mean of five solves against the mean of five at the shipped setting; the coolest-moving zone."""
import json, math, sys
from collections import defaultdict

cells = defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        cells[r["house"], r["day"]][r["law"], r["by"]] = [g for g in r["got"] if "error" not in g]


def mean(v):
    return sum(v) / len(v)


def spread(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / max(len(v) - 1, 1))


tally = defaultdict(list)
print("house, day             room at the shipped setting (its wander, standard deviation) | law: move K (x its standard error), cost a day")
for (h, d), c in sorted(cells.items(), key=lambda k: (k[0][1], k[0][0])):
    base = c.get(("now", 0.0))
    if not base:
        continue
    zones = range(len(base[0]["day"]))
    line = f"{h[:24]:24s} {d} " + "/".join(f"{mean([g['day'][z] for g in base]):.2f}" for z in zones) + " (" + "/".join(f"{spread([g['day'][z] for g in base]):.3f}" for z in zones) + ")"
    for law in ("now", "band", "shift", "pair"):
        got = c.get((law, 1.0))
        if not got:
            continue
        moves = []
        for z in zones:
            a, b = [g["day"][z] for g in got], [g["day"][z] for g in base]
            se = math.sqrt(spread(a) ** 2 / len(a) + spread(b) ** 2 / len(b)) or 1e-9
            moves.append((mean(a) - mean(b), se))
        m, se = min(moves)
        cost = mean([g["cost"] for g in got]) - mean([g["cost"] for g in base])
        pc = 100 * cost / max(mean([g["cost"] for g in base]), 0.01)
        line += f" | {law} {m:+.3f} ({m / se:+.0f}) {cost:+.2f} {pc:+.0f}%"
        tally[law, "ABCDGH".find(h[0]) >= 0].append((m, se, pc))
    print(line)
print("law, houses: cells; cooler by more than two standard errors; not told apart; warmer; median move; median cost")
for (law, six), v in sorted(tally.items()):
    ms, pc = sorted(m for m, _, _ in v), sorted(p for _, _, p in v)
    print(f"{law:5s} {'six' if six else 'others':6s} {len(v):2d}; {sum(m < -2 * s and m < -.005 for m, s, _ in v)}; {sum(abs(m) <= 2 * s or abs(m) <= .005 for m, s, _ in v)}; {sum(m > 2 * s and m > .005 for m, s, _ in v)}; "
          f"{ms[len(ms) // 2]:+.3f} ({ms[0]:+.3f} to {ms[-1]:+.3f}); {pc[len(pc) // 2]:+.1f} %")
