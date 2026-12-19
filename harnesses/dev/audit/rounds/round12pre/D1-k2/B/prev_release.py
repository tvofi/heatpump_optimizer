"""D1 step 2 extra: the previous release's persisted record driven to the first actuator write.

The previous release (v10.4.21; the baseline's custom_components equals v10.4.22's, so v10.4.21
is the last release whose code differs) writes every store through finite_boundary's real-saver
seeder, including the pump arbiter's record holding four written rows (a hold no restart
released). That document is loaded by the baseline through a full entry setup with duty control
wired; the first actuator writes (setup phase: background first solve) and the next cycle's are
compared with the same run on the baseline's own seeded record (null control: same rig).
Metric: count of (domain, service, entity, value) writes that differ between prev-record and
current-record runs, plus escapes / failed cycles of the prev-record run.
Generate the previous record (in a detached worktree at v10.4.21, from its root):
  PYTHONPATH=tests/hastub python3 <this dir>/dump_prev.py $TMPDIR/prev_seed.json
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/prev_release.py $TMPDIR/prev_seed.json
Expected: 0 differing writes, 0 escapes, cycles succeed.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json  # noqa: E402

import common as C  # noqa: E402


def writes(out, phase):
    return [(d, s, json.dumps(data, sort_keys=True)) for d, s, data in out["calls"].get(phase, [])]


def main() -> int:
    prev = json.load(open(sys.argv[1]))
    cur = C.seed()
    a = C.run(cur, cycles=1)
    b = C.run(prev, cycles=1)
    diff = 0
    for ph in ("setup", "c1"):
        wa, wb = writes(a, ph), writes(b, ph)
        d = len(set(wa) ^ set(wb)) + abs(len(wa) - len(wb)) * (set(wa) == set(wb))
        diff += d
        print(f"{ph}: current={wa}\n{ph}: previous={wb}")
    held = prev[C.PFX + "pump_duty"]["written"]
    print(f"previous record's held rows: {sorted(held)}")
    print(f"RESULT prev_write_diff={diff} writes")
    print(f"RESULT prev_escapes={len(b['escapes']) + len(b.get('task_errors') or [])} count")
    print(f"RESULT prev_cycle_failed={int(not all(b['success']))} flag")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
