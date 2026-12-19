"""D1 step 2, upgrade lines `LEDGER_STORE_VERSION v1->2` and `defrost.py:STORE_VERSION v1->2`.

Metric, per migration, over the healthy v1 record and N seeded mutants of it (store_fuzz.mutate):
  loader_raise  ledger only: coordinator._async_load_ledger on the document saved at version 1,
                then coordinator._build_data_dict, raises
  direct_raise  the migrate function itself raises (store.LedgerStore._async_migrate_func(1, 1, d);
                defrost.DefrostDerate.from_dict(d))
  escape/failed/repeat  as store_fuzz.py, the record loaded by a full entry setup (ledger saved at
                version 1 so the stub's migrate hook runs; defrost embedded in the accuracy store)
  silent_drop   defrost only: the record carries "factors", none is kept (factors equal the
                fresh learner's) and from_dict logs no WARNING
  claimed_kept  defrost only: from_dict logged "learned factors are kept" while it kept none of
                the record's non-default factors (the record's factors grid was unreadable)
Count key: raises from the production function, run outcome, the loaded DefrostDerate's factors.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/v1_migrations.py [N=200] [--direct]
          (--direct: only the migrate functions, no full-setup runs; the defrost perturbation's command)
Expected: 0 everywhere at baseline unless a finding names it.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio  # noqa: E402
import copy  # noqa: E402
import logging  # noqa: E402
import random  # noqa: E402

import common as C  # noqa: E402
from store_fuzz import mutate  # noqa: E402
from heatpump_optimizer import defrost  # noqa: E402
from heatpump_optimizer.ledger import REFERENCE_BASIS_META  # noqa: E402
from heatpump_optimizer.store import LedgerStore  # noqa: E402

V1_DEFROST = {
    "factors": [[0.8, 0.9], [0.7, 1.05], [0.6, 0.95], [1.02, 1.0], [1.0, 1.0], [1.0, 1.0]],
    "counts": [[3, 4], [10, 12], [20, 25], [5, 1], [0, 0], [0, 0]],
}


def v1_ledger(seed_payload):
    d = copy.deepcopy(seed_payload)
    for month in d["ledger"]["months"].values():
        month.get("meta", {}).pop(REFERENCE_BASIS_META, None)
    return d


def _flags(out, healthy):
    v = C.verdict(out, healthy)
    base = C.warn_templates(healthy, ("setup", "c1", "unload"))
    early = C.warn_templates(out, ("setup",)) - base
    late = C.warn_templates(out, ("c1",)) - base
    return {"escape": v["escape"], "failed": not out["success"] or not out["success"][-1],
            "repeat": bool(early & late)}, sorted(early & late)


def main() -> int:
    direct = "--direct" in sys.argv
    argv = [a for a in sys.argv[1:] if a != "--direct"]
    n = int(argv[0]) if argv else 200
    payloads = C.seed()
    lkey, akey = C.PFX + "ledger", C.PFX + "accuracy"
    ledger1 = v1_ledger(payloads[lkey])
    store = LedgerStore(C.FakeHass(), 2, lkey)

    # ---- ledger v1 -> 2 ----
    healthy = C.run(payloads, cycles=1)
    h1 = C.run({**payloads, lkey: ledger1}, versions={lkey: 1}, cycles=1)
    f, _ = _flags(h1, healthy)
    migrated = asyncio.run(store._async_migrate_func(1, 1, copy.deepcopy(ledger1)))
    stamped = sum(REFERENCE_BASIS_META in m.get("meta", {}) for m in migrated["ledger"]["months"].values())
    print(f"control ledger v1 healthy: {f} months_stamped={stamped}")
    tot = {"direct_raise": 0, "loader_raise": 0, "escape": 0, "failed": 0, "repeat": 0}
    for i in range(n):
        rng = random.Random(9001 + i)
        m, ops = mutate(ledger1, rng)
        try:
            asyncio.run(store._async_migrate_func(1, 1, copy.deepcopy(m)))
        except NotImplementedError:
            pass  # the default hook's answer for a non-dict root: surfaced, not a crash
        except Exception as exc:  # noqa: BLE001
            tot["direct_raise"] += 1
            print(f"ledger direct raise i={i} ops={ops} {type(exc).__name__}: {exc}"[:400])
        # the real loader (coordinator._async_load_ledger) on the v1 document, then publish
        C.st._DISK.clear(); C.st._VERSIONS.clear()
        C.st._DISK[lkey] = __import__("json").dumps(m); C.st._VERSIONS[lkey] = 1
        coord = C.fb._build_coord()
        try:
            asyncio.run(C.fb.LOADERS["ledger"](coord))
            coord._build_data_dict()
        except Exception as exc:  # noqa: BLE001
            tot["loader_raise"] += 1
            print(f"ledger loader raise i={i} ops={ops} {type(exc).__name__}: {exc}"[:400])
        if direct:
            continue
        out = C.run({**payloads, lkey: m}, versions={lkey: 1}, cycles=1)
        fl, rep = _flags(out, healthy)
        for k, on in fl.items():
            tot[k] += bool(on)
        if any(fl.values()):
            print(f"ledger i={i} ops={ops} {fl} escapes={out['escapes'][:1]} task={out.get('task_errors')} rep={rep[:2]}"[:600])
    for k, v in tot.items():
        print(f"RESULT ledger_v1_{k}={v} mutants")

    # ---- defrost v1 -> 2 ----
    acc = payloads[akey]
    h2 = C.run({**payloads, akey: {**acc, "defrost": V1_DEFROST}}, cycles=1)
    f, _ = _flags(h2, healthy)
    inst = defrost.DefrostDerate.from_dict(copy.deepcopy(V1_DEFROST))
    print(f"control defrost v1 healthy: {f} migrated={inst.migrated} factors={inst.factors}")
    tot = {"direct_raise": 0, "escape": 0, "failed": 0, "repeat": 0, "claimed_kept": 0, "silent_drop": 0}
    default = defrost.DefrostDerate().factors
    for i in range(n):
        rng = random.Random(7001 + i)
        m, ops = mutate(V1_DEFROST, rng)
        cap = []
        cap2 = []

        class _H(logging.Handler):
            def emit(self, r):
                cap.append(r.getMessage())
                cap2.append((r.levelno, r.getMessage()))
        h = _H()
        logging.getLogger(defrost.__name__).addHandler(h)
        try:
            got = defrost.DefrostDerate.from_dict(copy.deepcopy(m))
            kept_any = got.factors != default
            warned = any(lv >= logging.WARNING for lv, _x in cap2)
            if isinstance(m, dict) and "factors" in m and not kept_any and not warned:
                tot["silent_drop"] += 1
            if any("factors are kept" in x for x in cap) and not kept_any:
                tot["claimed_kept"] += 1
                if tot["claimed_kept"] <= 3:
                    print(f"defrost claimed_kept i={i} ops={ops}")
        except Exception as exc:  # noqa: BLE001
            tot["direct_raise"] += 1
            print(f"defrost direct raise i={i} ops={ops} {type(exc).__name__}: {exc}"[:400])
        finally:
            logging.getLogger(defrost.__name__).removeHandler(h)
        if direct:
            continue
        out = C.run({**payloads, akey: {**acc, "defrost": m}}, cycles=1)
        fl, rep = _flags(out, healthy)
        for k, on in fl.items():
            tot[k] += bool(on)
        if any(fl.values()):
            print(f"defrost i={i} ops={ops} {fl} escapes={out['escapes'][:1]} task={out.get('task_errors')} rep={rep[:2]}"[:600])
    for k, v in tot.items():
        print(f"RESULT defrost_v1_{k}={v} mutants")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
