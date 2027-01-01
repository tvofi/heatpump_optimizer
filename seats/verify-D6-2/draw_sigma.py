#!/usr/bin/env python3
"""verify-D6-2, drawn rows s4-14 and s4-18 ("the model's expected error, which grows further ahead"): sigma by lead for a measured record.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-2/draw_sigma.py"""
import sys; sys.path[:0] = [".", "custom_components", "tests"]
import harness  # noqa
from heatpump_optimizer.accuracy import AccuracyTracker
for rec in ({1.0: .3, 6.0: .6, 24.0: .4}, {1.0: .2, 6.0: .4, 24.0: .7}):
    a = AccuracyTracker(); a.lead_sigma = rec; a.lead_counts = {k: 50 for k in rec}
    print(rec, [(h, a.sigma(h)) for h in (.25, 1, 3, 6, 12, 20, 24, 30, 47)])
