"""D6 c_en_00 harness: is the warmest acceptable temperature "priced the same way as the
minimum, and just as firm" (en.json max_temperature description)?
Usage (from a tree root): PYTHONPATH=tests/hastub python3 h_penalty.py [ROOT]
Drives production optimizer.HeatPumpOptimizer._comfort_terms_batch (single-zone and
two-zone branches) on a one-step trajectory 1 K below the floor and 1 K above the ceiling,
same comfort_weight. Key: the penalty value the production seam returns.
RESULT false_rows = en.json units claiming the max is priced the same way as the min,
counted when the two breaches' penalties differ (0 when they are equal)."""
import sys, os, json, types
import numpy as np
root = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(root, 'tests/hastub')); sys.path.insert(0, root)
from custom_components.heatpump_optimizer import optimizer as o
ratios = []
for two in (False, True):
    fake = types.SimpleNamespace(config=types.SimpleNamespace(comfort_weight=5.0),
        model=types.SimpleNamespace(params=types.SimpleNamespace(two_zone_enabled=two)), _floor_l1_scale=1.0)
    lo, hi, tgt, band = np.array([[19.0]]), np.array([[23.0]]), np.array([[21.0]]), np.array([[4.0]])
    def pen(t):
        tr = np.array([[21.0, t]])
        p, _ = o.HeatPumpOptimizer._comfort_terms_batch(fake, tr, tr, tr, tgt, lo, hi, band)
        return float(p[0])
    pmin, pmax = pen(18.0), pen(24.0)
    # comfort pull removed: the pull term is returned separately, p is the bound penalty only
    ratios.append(pmin / pmax)
    print('two_zone', two, 'penalty_1K_below_min', round(pmin, 4), 'penalty_1K_above_max', round(pmax, 4), 'ratio', round(pmin / pmax, 3))
en = json.load(open(os.path.join(root, 'custom_components/heatpump_optimizer/translations/en.json')))
n = json.dumps(en).count('Priced the same way as the minimum')
print('claim_units', n)
print('RESULT false_rows=%d' % (n if any(abs(r - 1) > 1e-9 for r in ratios) else 0))
