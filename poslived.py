"""What the ready positions cost once the house has got used to them, beside the page's first-day figure: poslived.py OUT.jsonl <letters>

The same day nine times over, each from where the last plan ended; `lived` is the mean of the last four days less the same of the present settings."""
from money import *

f = open(sys.argv[1], "a")
for letter in sys.argv[2]:
    h = next(x for x in HOUSES if x.startswith(letter))
    o, i, (now, _e), s0 = lived(job(h), 9)
    f.write(json.dumps(dict(house=h, at="own", spend=[round(x, 2) for x in s0])) + "\n")
    for name, low in (("warmest", 20.0), ("cheapest", 18.0)):
        _o, _i, (r, _re), s = lived(job(h, {"min_temperature": low, "comfort_temp_night": low + 0.5}), 9)
        f.write(json.dumps(dict(house=h, at=name, page=round(o.settled_apart(now, r, i), 2), spend_first=round(s[0] - s0[0], 2),
                                lived=round(float(np.mean(s[-4:]) - np.mean(s0[-4:])), 2), spend=[round(x, 2) for x in s])) + "\n")
        f.flush()
