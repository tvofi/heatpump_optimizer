"""cmp_fuzz.py <base file> <head file> [worse by]: fuzz2.py's two outputs joined, the cases where the head prices worse than the base first."""
import json, sys
import numpy as np
read = lambda p: {r["case"]: r for r in map(json.loads, open(p, encoding="utf-8"))}
base, head, by = read(sys.argv[1]), read(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.02
both = sorted(set(base) & set(head))
groups = {}
for n in both:
    b, h = base[n], head[n]
    groups.setdefault(f"{b['lead']}/{b['hot'] if b['hot_day'] else 'none'}", []).append((h["err"] - b["err"], n))
print("cases", len(both))
for g, rows in sorted(groups.items()):
    d = np.array([x for x, _ in rows])
    print(f"{g:12s} {len(d):4d} cases: mean error base {np.mean([base[n]['err'] for _, n in rows]):.3f} head {np.mean([head[n]['err'] for _, n in rows]):.3f}; "
          f"worse by more than {by}: {int(np.sum(d > by))}, better: {int(np.sum(d < -by))}")
worst = sorted(((head[n]["err"] - base[n]["err"], n) for n in both), reverse=True)
for d, n in worst[:25]:
    if d <= by:
        break
    b, h = base[n], head[n]
    print(f"+{d:.3f} case {n}: {b['lead']}/{b['hot']} true {b['true']} gain {b['gain']} own {b['own']} sd {b['sd']} curve {b['curve']} asks {b['space_asks']} {b['share']:.2f} / {b['hot_asks']}, {b['a_day']}+{b['hot_day']} a day, "
          f"litres {b['litres']:.0f}, restart {b['restart']}, start {b['start']}, {b['seasons']}: base err {b['err']} folds {b['folds']} {b['path']}; head err {h['err']} folds {h['folds']} first {h['first']} {h['path']}")
