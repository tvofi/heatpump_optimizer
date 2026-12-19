"""D1 step 2, upgrade lines `CONFIG_ENTRY_VERSION vN->7` (N = 1..6).

Metric: over (a) the healthy entry at each old version and (b) every EntryConfig field set to a
corrupt value (rotating: garbage text, list, dict, -1e9, 1e14, None, True, "NaN"; the old
version rotating v1..v6; the value placed in options for odd indices, data for even), the count
of runs where __init__.py:async_migrate_entry returns False or raises, the migrated entry is not
at 7.2, setup escapes, the next cycle fails (last_update_success False) or a new WARNING+
template repeats in the next cycle.
Count key: the run's outcome (migrate's return, entry version after, escapes, success flags).
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/entry_migrate.py
Expected: every count 0 at baseline unless a finding names it.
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
from dataclasses import fields  # noqa: E402

import common as C  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

CORRUPT = ["garbage", ["x", 1], {"d": 1}, -1e9, 1e14, None, True, "NaN"]


def main() -> int:
    payloads = C.seed()
    healthy = C.run(payloads, cycles=1)
    totals = {"migrate_false": 0, "not_7_2": 0, "escape": 0, "failed": 0, "repeat": 0}
    examples: dict[str, list] = {k: [] for k in totals}

    def account(label, out):
        v = C.verdict(out, healthy) if "logs" in out else {"escape": bool(out["escapes"])}
        early = C.warn_templates(out, ("setup",)) - C.warn_templates(healthy, ("setup", "c1", "unload"))
        late = C.warn_templates(out, ("c1",)) - C.warn_templates(healthy, ("setup", "c1", "unload"))
        after = out.get("entry_after", (None, None))
        flags = {
            "migrate_false": not out.get("migrated", False),
            "not_7_2": after[:2] != (7, 2),
            "escape": v["escape"] or bool(out.get("task_errors")),
            "failed": not out["success"] or not out["success"][-1],
            "repeat": bool(early & late),
        }
        for k, on in flags.items():
            if on:
                totals[k] += 1
                if len(examples[k]) < 6:
                    examples[k].append((label, out["escapes"][:2], (out.get("task_errors") or [])[:2],
                                        sorted(early & late)[:2]))
        return flags

    for version in range(1, 7):
        out = C.run(payloads, cycles=1, entry_kw={"version": version, "data": C.CONFIG, "options": C.OPTIONS})
        f = account(f"healthy v{version}", out)
        print(f"healthy v{version}: " + " ".join(f"{k}={int(on)}" for k, on in f.items()))
    names = sorted(f.name for f in fields(EntryConfig) if f.metadata)
    for i, name in enumerate(names):
        bad = CORRUPT[i % len(CORRUPT)]
        version = 1 + i % 6
        data, options = dict(C.CONFIG), dict(C.OPTIONS)
        (options if i % 2 else data)[name] = bad
        out = C.run(payloads, cycles=1, entry_kw={"version": version, "data": data, "options": options})
        f = account(f"{name}={json.dumps(bad)} v{version}", out)
        if any(f.values()):
            print(f"{name}={json.dumps(bad)} v{version}: " + " ".join(f"{k}={int(on)}" for k, on in f.items() if on)
                  + f" escapes={out['escapes'][:1]} task_errors={(out.get('task_errors') or [])[:1]}")
    print(f"RESULT entry_runs={6 + len(names)} runs")
    for k, n in totals.items():
        print(f"RESULT entry_{k}={n} runs")
    for k, ex in examples.items():
        for e in ex:
            print(f"EXAMPLE {k} {e}"[:700])
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
