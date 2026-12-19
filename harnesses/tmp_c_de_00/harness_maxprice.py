#!/usr/bin/env python3
"""D6 c_de_00 harness: de.json says the comfort maximum is priced the same as the minimum and is
just as firm ("Gleich bepreist wie das Minimum ..." / "Wird wie das Minimum bepreist und ist ... ebenso fest").
Drives optimizer:HeatPumpOptimizer._comfort_terms_batch (single zone and two zone) on a trajectory 1 K and 0.1 K
below the minimum and the same distance above the maximum, at the default comfort_weight.
Run from a tree root: PYTHONPATH=.:tests/hastub python3 <this>
Key: penalty the production seam returns. ratio = penalty(over max) / penalty(under min); 1.0 = priced the same.
Prints RESULT false_rows=<n> where n = number of de units (2) claiming equal pricing when any ratio != 1."""
import numpy as np, types
from custom_components.heatpump_optimizer import optimizer as o
from custom_components.heatpump_optimizer import entry_config as ec
W = ec.EntryConfig.from_mapping({}).comfort_weight
def pen(t, two):
    me = types.SimpleNamespace(config=types.SimpleNamespace(comfort_weight=W),
        model=types.SimpleNamespace(params=types.SimpleNamespace(two_zone_enabled=two)), _floor_l1_scale=1.0)
    a = np.array([[21.0, t]])
    return float(o.HeatPumpOptimizer._comfort_terms_batch(me, a, a, a, np.array([21.0]), np.array([19.0]),
                                                          np.array([23.0]), np.array([2.0]))[0][0])
ratios = []
for two in (False, True):
    for d in (1.0, 0.1):
        under, over = pen(19.0 - d, two), pen(23.0 + d, two)
        ratios.append(over / under)
        print(f'two_zone={two} breach={d} K  under_min={under:.4f}  over_max={over:.4f}  ratio={over/under:.3f}')
equal = all(abs(r - 1.0) < 1e-9 for r in ratios)
print(f'RESULT false_rows={0 if equal else 2} min_ratio={min(ratios):.3f} max_ratio={max(ratios):.3f}')
