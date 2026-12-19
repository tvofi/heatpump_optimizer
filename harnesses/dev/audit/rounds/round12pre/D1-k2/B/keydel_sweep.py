"""D1 step 2 complement: every dict key of every store's healthy record deleted, one at a time
(missing keys, exhaustively rather than sampled), loaded through finite_boundary's per-store
real loader (fb.LOADERS, via fb._a4_load: loader, snapshot best_restore, the restore service,
coordinator._build_data_dict).
Metric: count of (store, deleted key path) whose load or publish raises (fb._a4_load escapes).
Count key: exceptions from the production loader/publish.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/keydel_sweep.py
Expected: every escape listed is a finding's seam (the price_tiles day row's keys) or 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import copy  # noqa: E402

import common as C  # noqa: E402

fb = C.fb


def dict_keys(obj, path=()):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield path + (k,)
            yield from dict_keys(v, path + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:2]):
            yield from dict_keys(v, path + (i,))


def main() -> int:
    seeds = fb._a4_seed()
    total = esc = 0
    today = C.dt_util.now().date()
    for key, healthy in seeds.items():
        healthy = copy.deepcopy(healthy)
        if key.endswith("_ledger"):  # tile days inside the horizon, so every key is read
            for k, row in enumerate(healthy["price_tiles"]["target_plus_1"]["days"]):
                row["day"] = (today - C.timedelta(days=2 - k)).isoformat()
        base, _ = fb._a4_load(key, healthy)
        if base:
            print(f"control {key}: {base}")
        for path in dict_keys(healthy):
            m = copy.deepcopy(healthy)
            cur = m
            for p in path[:-1]:
                cur = cur[p]
            del cur[path[-1]]
            total += 1
            escapes, _ = fb._a4_load(key, m)
            new = [e for e in escapes if e not in base]
            if new:
                esc += 1
                print(f"ESCAPE {key.replace(C.PFX, '')} del {'/'.join(map(str, path))}: {new}")
    print(f"RESULT keydel_cases={total} cases")
    print(f"RESULT keydel_escapes={esc} cases")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
