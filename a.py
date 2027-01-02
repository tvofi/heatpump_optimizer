import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from own import *
print("TREE", os.path.basename(os.getcwd()))
D = ["partial", "dhw-only", "partial", "dhw-only", "dhw-only", "partial"]
measure("null: takes at once", D)
for how, l in (("late", 1), ("late", 3), ("late", 7), ("ignores", 0), ("raises", 0)): measure(f"{how} {l}", D, how=how, late=l)
for l in (1, 3, 6, 12): measure(f"takes at once, reports {l} late", D, report="late", rlate=l)
measure("reports the opposite duty", D, report="wrong")
measure("reports nothing (unknown)", D, report="none")
measure("reports a word no table has", D, report="bogus")
for p in (2, 3, 4, 5, 6, 7):
    measure(f"flips every {p} min by itself", D, how="ignores", own={m: ("DHW" if (m // p) % 2 else "Heating") for m in range(0, 90, p)})
measure("number call fails minutes 15-24", D, numfail=range(15, 25))
measure("number call fails minute 15 only", D, numfail=(15,))
measure("number and mode call fail", D, how="raises", numfail=range(0, 90))
print("-- pump charges by itself in capped (quiet or fuse) heating steps after a hard charge")
Q = ["partial", "chg"] + ["low"] * 14
for how in ("ignores",):
    measure("quiet: hard charge served at 15-29, own charge 60-105", Q, how=how, own={15: "DHW", 30: "Heating", 60: "DHW", 105: "Heating"})
    measure("quiet: own charge 60 to the end", Q, how=how, own={15: "DHW", 30: "Heating", 60: "DHW"})
measure("quiet: hard heat earlier, heats by itself in low charge", ["hard", "chglow", "chglow", "chglow", "chglow", "partial"], how="ignores", own={0: "Heating"})
measure("pump takes modes, then own charge 60-105", Q, own={60: "DHW", 105: "Heating"})
measure("low charge known, own charge in hard heating", ["partial", "chglow"] + ["hard"] * 8, how="ignores", own={15: "DHW", 30: "Heating", 60: "DHW", 105: "Heating"})
