"""What one degree more by day costs by the thermostat's day, the figure today's Plan tab shows: refday.py OUT.jsonl LETTERS DAYS  (no solve)

kWh a day of a thermostat at 21 and at 22 by day (``reference_day``), and the forecast's mean price the tab prices their difference at."""
import sys
from day import *

f = open(sys.argv[1], "a")
for d in sys.argv[3].split(","):
    for letter in sys.argv[2]:
        name = next(h for h in HOUSES if h.startswith(letter + " "))
        HOUSES[name]["price"], HOUSES[name]["wx"] = DAYS[d]
        LAW.update(law="now", by=0.0)
        kwh = []
        for by in (0.0, 1.0):
            o, i = start(name, by)
            kwh.append(round(float(o.reference_day(i)[1]), 3))
        price = float(np.mean(np.asarray(i.forecast.prices, float)[:96]))
        f.write(json.dumps(dict(house=name, day=d, kwh=kwh, price=round(price, 4), sek=round((kwh[1] - kwh[0]) * price, 2))) + "\n")
        f.flush()
