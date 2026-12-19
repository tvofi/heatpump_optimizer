"""D1 step 2, upgrade lines: each store's version handling under a full entry setup.

Metric (per store, per arm): whether the run (setup -> background first solve -> one more
cycle -> unload) escapes, fails a cycle, repeats a new warning in the next cycle, logs no
WARNING naming the store, or lets a later save overwrite the document, for
  higher     the healthy record saved at version+1 (a newer release's document)
  lower      saved at version 0 (no migration exists below v1)
  envelope   Store.async_load raising KeyError('version') -- real Home Assistant's
             _async_load_data on a file whose envelope has no "version" (or a None one:
             TypeError), which the hastub cannot express
Count key: the run's outcome and the stub disk after unload.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py [store ...] [--arms=higher,lower,envelope_keyerror,envelope_typeerror]
Expected: 0 escapes, 0 failed cycles, higher-version document kept on disk, per store.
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
from store_fuzz import key_of  # noqa: E402

STORES = [s.strip() for s in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stores.txt"))]


def main() -> int:
    payloads = C.seed()
    healthy = C.run(payloads, cycles=1)
    orig = C.st.Store.async_load
    totals = {"escape": 0, "failed": 0, "repeat": 0, "unwarned": 0, "overwritten": 0}
    args = [a for a in sys.argv[1:] if not a.startswith("--arms=")]
    arms = next((a[7:].split(",") for a in sys.argv[1:] if a.startswith("--arms=")),
                ["higher", "lower", "envelope_keyerror", "envelope_typeerror"])
    only = args or STORES
    for store in only:
        key = key_of(store)
        for arm in arms:
            versions = {}
            if arm == "higher":
                versions = {key: 2 if store not in ("ledger",) else 3}
            elif arm == "lower":
                versions = {key: 0}
            if arm.startswith("envelope"):
                exc = KeyError("version") if arm.endswith("keyerror") else TypeError("'>' not supported")

                async def boom(self, _k=key, _e=exc):
                    if self._key == _k:
                        raise _e
                    return await orig(self)
                C.st.Store.async_load = boom
            try:
                out = C.run(payloads, versions=versions, cycles=1)
            finally:
                C.st.Store.async_load = orig
            v = C.verdict(out, healthy)
            early = C.warn_templates(out, ("setup",)) - C.warn_templates(healthy, ("setup", "c1", "unload"))
            late = C.warn_templates(out, ("c1",)) - C.warn_templates(healthy, ("setup", "c1", "unload"))
            names_store = any(store in m or key in m for ph, lv, n, t, m in out.get("logs", ())
                              if lv >= 30 and ph in ("setup", "c1"))
            flags = {
                "escape": v["escape"],
                "failed": not out["success"] or not out["success"][-1],
                "repeat": bool(early & late),
                "unwarned": not names_store,
                "overwritten": arm == "higher" and out.get("disk_after", {}).get(key) != json.dumps(payloads[key]),
            }
            for k, on in flags.items():
                totals[k] += bool(on)
            print(f"{store:18s} {arm:20s} " + " ".join(f"{k}={int(bool(on))}" for k, on in flags.items())
                  + (f" escapes={out['escapes']} task_errors={out.get('task_errors')}" if v["escape"] else "")
                  + (f" repeat={sorted(early & late)[:2]}" if early & late else ""))
    for k, n in totals.items():
        print(f"RESULT versions_{k}={n} runs")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
