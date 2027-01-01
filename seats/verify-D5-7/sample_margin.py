#!/usr/bin/env python3
"""The 4.081 margin sampled unit L77864 states: objective gap of the no-valve cell, from the section's own code.
Run from an export root without AppleDouble files: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-7/sample_margin.py"""
import os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "1")
sys.path.insert(0, 'tests')
import harness  # noqa: F401
import numpy as np
from datetime import datetime, timezone
from profiles import solve_inputs
L = open('tests/features.py').read().split('\n')
g = {'np': np, 'datetime': datetime, 'UTC': timezone.utc, 'solve_inputs': solve_inputs}
exec(compile('\n'.join(L[77886:77952]), 'tests/features.py', 'exec'), g)
print('RESULT margin', round(g['_sp_ctl_obj'] - g['_sp_fix_obj'], 4), 'stated 4.081')
