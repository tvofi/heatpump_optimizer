"""The 15-minute capacity house, each money scale twice: is the plan the same twice, and what does the whole objective say?

python3 cap15.py (from a tree root, comfort_money.py beside it)."""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfort_money as M
ORIG = M.ORIG
seen = {}
def keep(self, *, inputs):
    r = ORIG(self, inputs=inputs); seen['r'] = r; return r
M.ORIG = keep
for name in sys.argv[1:] or ["capacity_tariff_15min"]:
    for k in (1.0, 1.0, 0.0625, 16.0, 0.09, 0.09, 0.65, 0.65, 15.0, 35.0):
        b = M.solve(name, k, k, 5.0)
        r = seen['r']
        num = {a: round(float(getattr(r, a)) / k, 4) for a in dir(r) if not a.startswith('_') and ('cost' in a or 'objective' in a or 'peak' in a)
               and isinstance(getattr(r, a), (int, float)) and not isinstance(getattr(r, a), bool)}
        print(name, k, hashlib.sha1(b['p'].tobytes()).hexdigest()[:8], round(b['cost'], 4), 'max kW', round(float(b['p'].max()), 3), 'kWh', round(float(b['p'].sum() * b['dt']), 2),
              'mean', round(b['mean'], 3), 'under', round(b['breach'], 4), num, flush=True)
