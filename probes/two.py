"""The two checks of tests/features.py that read the solver's charge for three peaks on a plateau, on one tree."""
import os, sys
tree = sys.argv[1]
for p in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, os.path.join(tree, p))
import numpy as np
from heatpump_optimizer import tariff
B = tariff.PeakBilling


def one(plan, load, bill):
    return float(tariff.peak_cost_batch(np.asarray(plan, dtype=float)[None], load, bill)[0])


bill = B(6.0, 20.0, 60, 1.0, 3, distinct_days=False)
base = one(np.full(24, 7.0), np.zeros(24), bill)
fd = [(one(np.where(np.arange(24) == i, 7.0001, 7.0), np.zeros(24), bill) - base) / 1e-4 for i in (0, 6, 12, 18)]
mixed = np.concatenate([np.full(24, 8.0), np.linspace(4.0, 7.9, 72)])
got = one(mixed, np.zeros(96), B(3.0, 20.0, 15, 0.25, 3, distinct_days=False))
print(tree.split("-")[-1], "tied FD", [round(x, 3) for x in fd], "each in (1, 8):", all(1.0 < g < 8.0 for g in fd), "| mixed plateau", got, "under 300:", got < 300.0)
