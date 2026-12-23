"""D1 step 2, upgrade lines `CONFIG_ENTRY_VERSION vN->7`: a choice option stored as a list or a
dict survives async_migrate_entry and raises in EntryConfig.from_mapping, so setup fails.

Metric: over every EntryConfig field whose parse is entry_config._one_of (enumerated from the
tree by the parse's qualified name; separately, every field is tried with a list and a dict and
the raising set printed as unhashable_fields), each stored as ["x", 1] and as {"d": 1} in an entry at each old
version v1..v6, the number of runs where __init__.py:async_migrate_entry returns True (the
entry is migrated) and the following full setup (tests/harness.py:ha_setup_entry) escapes.
Null control: the same fields stored as the text "garbage" (the parse's default path) and the
healthy entry at each version: 0 escapes.
Count key: the setup outcome (escape list), never the input.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/entry_choice.py
Expected at baseline: unhashable_fields=10, failed_setups=120 (10 fields x 2 values x 6 versions),
  control_failed_setups=0.
Perturbation: entry_config._one_of returns
  `lambda value, default: value if isinstance(value, str) and value in allowed else default`
  -> unhashable_fields=0, failed_setups=0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dataclasses import fields  # noqa: E402

import common as C  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

BAD = (["x", 1], {"d": 1})


def main() -> int:
    raising = []
    # the choice fields: those parsed by entry_config._one_of (by the parse's qualified name, so a
    # perturbed parse drives the same set)
    choice = sorted(f.name for f in fields(EntryConfig)
                    if f.metadata and ("_one_of" in getattr(f.metadata["parse"], "__qualname__", "") or type(f.metadata["parse"]).__name__ == "_OneOf"))
    print(f"choice fields ({len(choice)}): {choice}")
    for f in fields(EntryConfig):
        if not f.metadata:
            continue
        for v in BAD:
            try:
                EntryConfig.from_mapping({f.name: v})
            except Exception:  # noqa: BLE001
                raising.append(f.name)
                break
    print(f"fields whose parse raises on a list or dict: {sorted(raising)}")
    payloads = C.seed()
    failed = control_failed = migrated_true = 0
    for version in range(1, 7):
        out = C.run(payloads, cycles=0, entry_kw={"version": version, "data": C.CONFIG, "options": C.OPTIONS})
        control_failed += bool(out["escapes"])
        for name in choice:
            for v in BAD + ("garbage",):
                options = {**C.OPTIONS, name: v}
                out = C.run(payloads, cycles=0, entry_kw={"version": version, "data": C.CONFIG, "options": options})
                if v == "garbage":
                    control_failed += bool(out["escapes"])
                    continue
                migrated_true += bool(out.get("migrated"))
                if out.get("migrated") and out["escapes"]:
                    failed += 1
                    if version == 1:
                        print(f"v{version} {name}={v!r}: {out['escapes'][0][:110]}")
    print(f"RESULT unhashable_fields={len(raising)} fields")
    print(f"RESULT migrated_true={migrated_true} runs")
    print(f"RESULT failed_setups={failed} runs")
    print(f"RESULT control_failed_setups={control_failed} runs")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
