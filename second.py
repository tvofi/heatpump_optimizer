"""The second day as the lasting figure, on every ask of money.py: second.py MONEY.jsonl OUT.jsonl <letters>

second: the same day solved once more from where the first plan ends, tried less present; no money rule. lived: money.py's."""
from money import *

truth = {(r["house"], r["ask"]): r for r in map(json.loads, open(sys.argv[1]))}
f = open(sys.argv[2], "a")
for letter in sys.argv[3]:
    h = next(x for x in HOUSES if x.startswith(letter))
    _o, _i, _n, s0 = lived(job(h), 2)
    for a, t in [(a, t) for (house, a), t in truth.items() if house in (h,)]:
        s = lived(job(h, change(HOUSES[h]["cfg"], a)), 2)[3]
        f.write(json.dumps(dict(house=h, ask=a, day=t["day"], first=t["between"], second=round(s[1] - s0[1], 2), lived=t["lived"], repeat=round(s[0] - s0[0] - t["spend"], 2))) + "\n")
        f.flush()
