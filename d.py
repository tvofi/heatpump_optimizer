"""A disinfection the optimizer holds over capped heating steps, on a pump that takes every mode; and the age of the kept value."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from own import *
from dataclasses import replace
print("TREE", os.path.basename(os.getcwd()))
Q = ["partial", "chg"] + ["low"] * 14
def cyc(a, b):
    def hook(r, m, when):
        if when == "before" and m == 0:
            i = r.coord.arbiter_inputs
            r.coord.arbiter_inputs = lambda: replace(i(), cycle_duty="dhw", disinfecting=True) if a <= r.mm() < b else i()
    return hook
r, w, _ = measure("obedient pump, disinfection held 120 to 210 over low steps", Q, hook=cyc(120, 210)); print("   ", w, [(m, x) for m, x in enumerate(r.truth) if not m or r.truth[m-1] != x])
# off and on again between: does the kept value survive
def offon(r, m, when):
    if when == "before" and m == 50: r.coord._mode = "off"
    if when == "before" and m == 80: r.coord._mode = "auto"
r, w, _ = measure("off 50-80, own charge 120 on", Q, how="ignores", own={15: "DHW", 30: "Heating", 120: "DHW"}, hook=offon); print("   ", w)
LONG = ["partial", "chg"] + ["low"] * 94
r, w, _ = measure("own charge 23 h after the last hot-water step", LONG, how="ignores", own={15: "DHW", 30: "Heating", 1380: "DHW"}); print("   ", w)
