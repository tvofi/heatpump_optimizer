import sys, traceback, math
exec(open('<box>/w3/ledger_takeout.py').read().replace('for n, (name, edits)', 'for n, (name, edits) in []:#'))
import collections
# where production raises at elapsed=0
m = base
src = case.__code__
real = m.interval_parts
for i in range(500):
    out = case(m, i, "zero", "normal")
    if out[-1] == "RAISE ZeroDivisionError":
        try:
            pend = {"when": T0, "spot_price": 1.3, "grid_fee": .3, "price_steps": []}
            parts = m.interval_parts(pend, 0.0); print("parts ok", [p.hours for p in parts])
            led = m.MonthlyLedger(); m.book_metered(led, parts[0], m.Metered(0., 0., 0., ("", 0.), 3.), 1.0, pend)
        except Exception: traceback.print_exc()
        break
# first fee_sek difference
a, b = base, load(EDITS["fee_sek: if share.. else"], 9)
shown = 0
for i in range(3000):
    x, y = case(a, i, "random", "normal"), case(b, i, "random", "normal")
    v = cmp(x, y)
    if isinstance(v, str) or v > 1e-9:
        if isinstance(v, str): d = (len(x), len(y))
        else: d = max(((abs(p-q), p, q) for p, q in zip(x, y) if isinstance(p, float) and p == p and q == q), default=None)
        print("case", i, v, d); shown += 1
        if shown == 4: break
