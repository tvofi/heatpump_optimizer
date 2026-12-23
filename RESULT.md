tree=084aaecc6878389f68b4c6d342e3fe8ffa51ce22
VERDICT: RUNNING
features_model.py rc=0 (PYTHONPATH=tests/hastub, run on the tree above)
FAIL/XPASS lines (strict, excluding XFAIL known-defect lines):
(none)
XFAIL known-defect lines (expected failures, not FAIL):
399:  XFAIL (known defect) flat-price 1z valved (carnot=True): deferred_energy_cost credits cap COP, creating phantom savings  [sav=1.6533 def=-4.6834 buf=26.60->48.23]
402:  XFAIL (known defect) flat-price 2z unvalved: equilibrium savings delta exceeds tolerance  [sav=-2.3952 sav%=-14.49% def=4.7357]
