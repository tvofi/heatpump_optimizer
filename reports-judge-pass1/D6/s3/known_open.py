#!/usr/bin/env python3
"""D6-s3: open findings met in these cells, re-executed. Metric: 1 when the recorded mismatch still shows.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/known_open.py
Expected (exact): both 1. Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B3, 4 cores, Linux.
Perturbation: a constant wind factor takes D6-s6-05 to 0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
sys.path[:0] = [".", "custom_components", "tests"]
import harness  # noqa: E402,F401
import numpy as np  # noqa: E402
from custom_components.heatpump_optimizer import narrative, slot_drivers  # noqa: E402
wind = np.ones(48); wind[8:] = 1.5
flat = slot_drivers.harsher_ahead(np.ones(48), np.zeros(48), np.full(48, 21.0), 48, 0.5).any()
got = slot_drivers.harsher_ahead(wind, np.zeros(48), np.full(48, 21.0), 48, 0.5).any()
print(f"RESULT D6-s6-05={int(got and not flat)} flag  (steps tagged 'before colder weather' at a constant 0 C, wind rising; flat wind: {flat})")
text = open(narrative.__file__, encoding="utf-8").read()
print(f"RESULT D6-s6-11={int('att lyfta golvet för ett rum' in text and 'over gulvet' in text)} flag  (Swedish, Norwegian and Danish narratives say the physical floor)")
