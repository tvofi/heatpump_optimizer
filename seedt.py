"""seed.py's rows in one table: seedt.py FILE..."""
import json
import statistics as st
import sys
rows = [json.loads(x) for p in sys.argv[1:] for x in open(p)]
k = lambda x, q: sorted(x)[min(len(x) - 1, int(q * len(x)))]
for w, i in (("from_now", 1), ("from_plan", 2)):
    for a in sorted({r["age"] for r in rows}):
        rs = [r for r in rows if r["age"] == a and r["ask"] != "restated"]
        e = [abs(r[w] - r["truth"]) / r["day"] * 100 for r in rs]
        d = [abs(r["low"][i] - r["low"][0]) for r in rs]
        big = [r for r in rs if abs(r["truth"]) >= 0.03 * r["day"]]
        lost = [f"{r['house'][0]}:{r['ask']}" for r in big if r[w] * r["truth"] < 0 or abs(r[w]) < 0.01 * r["day"]]
        null = [abs(r[w]) / r["day"] * 100 for r in rows if r["age"] == a and r["ask"] == "restated"]
        print(f"{w:10s} age {a}: error % of the day {st.median(e):.1f} {k(e, .9):.1f} {max(e):.1f}; coldest room K {st.median(d):.2f} {k(d, .9):.2f} {max(d):.2f}; n={len(e)}; moved {len(big)}, lost {len(lost)} {lost}; restated worst {max(null):.2f} %; mean Pi s {st.mean(r['pi'][i - 1] for r in rs):.1f}")
