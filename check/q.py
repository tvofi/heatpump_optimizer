"""The numbers for the five questions, from points.json and one_date.py. q.py <design folder>."""
import sys, statistics as st, datetime as dt
sys.path.insert(0, sys.argv[1]); import one_date as o
T = o.load(); W = T["written"]; med = st.median; left = o.left
D = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%d %b %H:%M")
parts = lambda n, r="written": o.parts(T[r][n])
print("## answers given"); 
for n in (10, 11):
    for k, P in parts(n).items():
        ok = [p for p in P if not o.reasons(p)]
        print(n, k, f"dated {len(ok)} of {len(P)}, on {len({int(p['t']//86400) for p in ok})} of {len({int(p['t']//86400) for p in P})} days")
print("## runs of days: held per day (all points of the day held)")
for n in (10, 11):
    for k, P in parts(n).items():
        ok = [p for p in P if not o.reasons(p)]; d = {}
        for p in ok: d.setdefault(int(p["t"] // 86400), []).append(o.early(p) <= left(p) <= 1.65 * o.likely(p))
        print(n, k, "days", len(d), "all held", sum(map(all, d.values())), "none held", sum(not any(v) for v in d.values()))
print("## misses: too early (closed after D2) or too late (closed before E), 1.65; by how many hours")
for n in (10, 11):
    for k, P in parts(n).items():
        ok = [p for p in P if not o.reasons(p)]
        a = [left(p) - 1.65 * o.likely(p) for p in ok if left(p) > 1.65 * o.likely(p)]; b = [o.early(p) - left(p) for p in ok if left(p) < o.early(p)]
        print(n, k, len(ok), "closed after D2", len(a), "median h", a and round(med(a)), "max", a and round(max(a)), "| closed before E", len(b), "median h", b and round(med(b)))
print("## null range: a width that reads no roster. 10th to 90th percentile of the other round's hours left on dated points")
for n in (10, 11):
    q = [left(p) for p in W[21 - n] if not o.reasons(p)]; lo, hi = o.quant(q, .1), o.quant(q, .9)
    for k, P in parts(n).items():
        ok = [p for p in P if not o.reasons(p)]
        w = lambda l, h, x: (h - l + 10 * max(0, l - x) + 10 * max(0, x - h)) / 24     # interval score at 80 %, days, lower is better
        print(n, k, "range held", round(o.share(lambda p: o.early(p) <= left(p) <= 1.65 * o.likely(p), ok), 2), "null held", round(o.share(lambda p: lo <= left(p) <= hi, ok), 2),
              "null width d", round((hi - lo) / 24, 1), "| mean interval score d: range", round(st.mean(w(o.early(p), 1.65 * o.likely(p), left(p)) for p in ok), 1), "null", round(st.mean(w(lo, hi, left(p)) for p in ok), 1))
print("## 'not before' floors on every point with a value, no refusal: share that closed at or after it; median days short")
ch = lambda p: p["chain"] * p["lead_h"] + 3 if p["lead_h"] else None
mx = lambda p: max(o.early(p), ch(p)) if o.early(p) and ch(p) else None
for nm, f in (("E", o.early), ("chain x lead + 3 h", ch), ("later of both", mx)):
    for n in (10, 11):
        for k, P in parts(n).items():
            q = [p for p in P if f(p) is not None]; g = [left(p) - f(p) for p in q]
            print(f"{nm} | {n} {k} | {len(q)} of {len(P)} | {sum(x >= 0 for x in g) / len(g):.2f} | {med(g) / 24:.1f} | worst {min(g):.0f} h")
print("## net flow sign: median hours left with fall > 0 and with fall <= 0; and the middle/last split")
for n in (10, 11):
    a = [left(p) for p in W[n] if o.fall(p) > 0]; b = [left(p) for p in W[n] if o.fall(p) <= 0]
    print(n, "falling", len(a), round(med(a)), "not", len(b), round(med(b)), "| last 5 d falling", sum(o.fall(p) > 0 for p in parts(n)["last 5 d"]))
print("## refusal sets: dated, miss of D1, range held, width d")
for nm, use in (("designed", {"carry", "inflow", "stale"}), ("no stale", {"carry", "inflow"}), ("no carry", {"inflow", "stale"}), ("inflow only", {"inflow"})):
    for n in (10, 11):
        for k, P in parts(n).items():
            ok = [p for p in P if not use & set(o.reasons(p)) and o.likely(p)]
            print(nm, n, k, len(ok), round(o.miss(o.likely, ok)), round(o.share(lambda p: o.early(p) <= left(p) <= 1.65 * o.likely(p), ok), 2), round(med(1.65 * o.likely(p) - o.early(p) for p in ok) / 24, 1))
print("## ablation in round 11's middle: which points change held, on which days")
ok = [p for p in parts(11)["middle"] if not o.reasons(p)]
for nm, kw in (("chain", dict(chain=0)), ("repair", dict(repair=0)), ("3 h", dict(close=0)), ("repair and 3 h", dict(repair=0, close=0))):
    f = lambda p: o.likely(p, **kw); lost = [p for p in ok if 1.65 * o.likely(p) >= left(p) > 1.65 * f(p)]
    print(nm, "held", round(o.share(lambda p: 1.65 * f(p) >= left(p), ok), 2), "lost", len(lost), [D(p["t"]) for p in lost], "short by h", [round(left(p) - 1.65 * f(p)) for p in lost])
cp = lambda p: max(1, p["merges72"] / p["closed72"]) if p["closed72"] else 1
f = lambda p: max(p["open"] / (o.fall(p) / 72), p["chain"] * p["lead_h"]) + 3
print("without merges per batch and repair: held", [(n, k, round(o.share(lambda p: 1.65 * f(p) >= left(p), [p for p in P if not o.reasons(p)]), 2)) for n in (10, 11) for k, P in parts(n).items()])
print("chain part is the longer one at", [(n, sum(o.likely(p) > o.likely(p, chain=0) for p in W[n] if not o.reasons(p))) for n in (10, 11)])
print("## round 12, from 27 December; both readings")
for r in ("written", "derived"):
    for p in T[r][12][-17:]:
        x = o.likely(p); e = o.early(p)
        print(r, D(p["t"]), "open", p["open"], "then", p["open_then"], "moved", p["moved"], "closed72", p["closed72"], "fall", o.fall(p), "chain", p["chain"], "carries72", p["carries72"], o.reasons(p) or "dated",
              "| without the carry refusal:", f"{D(p['t'] + e * 3600)} to {D(p['t'] + 1.65 * x * 3600)}" if x and "inflow" not in o.reasons(p) else "none", "| chain floor", D(p["t"] + ch(p) * 3600) if ch(p) else None)
print("round 12 dated", sum(not o.reasons(p) for p in W[12]), "of", len(W[12]))
print("## with the not-checked rule: points of rounds 10 to 12 that could have a range, no batch having resume.checked: 0")
