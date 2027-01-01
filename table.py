"""The answers against the truth, from asks.py's rows: table.py FILE...

Truth: whole(ask) - whole(nothing), both at the page's instant. Each way's error in SEK of the day's plan and in degrees."""
import json
import statistics as st
import sys

rows = [json.loads(x) for p in sys.argv[1:] for x in open(p)]
plan = {r["house"]: r for r in rows if r["ask"] == "plan in hand"}
base = {(r["house"], r["age"]): r for r in rows if r["ask"] == "nothing"}
WAYS = ("whole - plan in hand (today)", "quick - quick", "whole - quick", "quick - plan in hand", "cont - quick")
err = {w: {0: [], 2: []} for w in WAYS}
deg = {w: {0: [], 2: []} for w in WAYS}
sign = {w: [0, 0] for w in WAYS}
print("nothing asked, age 2 steps: whole now less plan in hand (spend, settled), quick now less whole now")
for (h, a), b in sorted(base.items()):
    if a:
        p = plan[h]
        print(f"  {h:32s} {b['full']['cost'] - p['cost']:+6.2f} {b['full']['settled'] - p['settled']:+6.2f} of {p['cost']:.1f};"
              f" {b['quick']['settled'] - b['full']['settled']:+6.2f} SEK {b['quick']['low'] - b['full']['low']:+5.2f} K; Pi s {b['full']['pi']} / {b['quick']['pi']}")
print()
for r in rows:
    if "full" not in r or r["ask"] == "nothing":
        continue
    b, p, a = base[r["house"], r["age"]], plan[r["house"]], r["age"]
    true, tlow = r["full"]["settled"] - b["full"]["settled"], r["full"]["low"] - b["full"]["low"]
    got = {WAYS[0]: (r["full"]["cost"] - p["cost"], r["full"]["low"] - p["low"]),
           WAYS[1]: (r["quick"]["settled"] - b["quick"]["settled"], r["quick"]["low"] - b["quick"]["low"]),
           WAYS[2]: (r["full"]["settled"] - b["quick"]["settled"], r["full"]["low"] - b["quick"]["low"]),
           WAYS[3]: (r["quick"]["settled"] - p["settled"], r["quick"]["low"] - p["low"])}
    if "cont" in r:
        got[WAYS[4]] = (r["cont"]["settled"] - b["quick"]["settled"], r["cont"]["low"] - b["quick"]["low"])
    big = 0.03 * p["settled"]
    for w, (m, d) in got.items():
        err[w][a].append(abs(m - true) / p["settled"] * 100)
        deg[w][a].append(abs(d - tlow))
        if abs(true) >= big:
            sign[w][0] += 1
            sign[w][1] += m * true < 0 or abs(m) < big / 3
    print(f"{r['house'][:20]:20s} {a} {r['ask']:14s} true {true:+6.2f} {tlow:+5.2f} | today {got[WAYS[0]][0]:+6.2f} | q-q {got[WAYS[1]][0]:+6.2f} {got[WAYS[1]][1]:+5.2f} | w-q {got[WAYS[2]][0]:+6.2f}"
          + (f" | cont {got[WAYS[4]][0]:+6.2f} {got[WAYS[4]][1]:+5.2f}" if WAYS[4] in got else "") + f" | Pi s {r['full']['pi']} {r['quick']['pi']}" + (f" {r['cont']['pi']}" if "cont" in r else ""))
print("\nerror in % of the day's cost: median, 9 of 10, worst; coldest room K; asks that truly move 3 % or more, and how many of them read under 1 % or the wrong way")
for w in WAYS:
    for a in (0, 2):
        e, d = sorted(err[w][a]), sorted(deg[w][a])
        if e:
            k = lambda x, q: x[min(len(x) - 1, int(q * len(x)))]
            print(f"  {w:30s} age {a}: {st.median(e):5.1f} {k(e, .9):5.1f} {e[-1]:5.1f}   {st.median(d):4.2f} {k(d, .9):4.2f} {d[-1]:4.2f}   n={len(e)}")
    print(f"  {w:30s} moved {sign[w][0]}, lost {sign[w][1]}")
