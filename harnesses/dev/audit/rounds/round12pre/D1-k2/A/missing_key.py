"""D1 step 2: a stored record missing a key its consumer indexes is admitted and its KeyError escapes.

Metric (per case, one seeded healthy disk with one key removed from one record of the ledger store):
  setup_failed  = boots (of 2: first boot, then a restart on the disk the first left) whose
                  ``async_setup_entry`` raised (ConfigEntryNotReady: the entry never loads)
  load_raised   = boots in which a startup task (the store's loader) ended in an exception
  ledger_fields_lost = top-level fields of the ledger document, after the first boot and a forced
                  ledger save, that differ from the healthy control's, the field holding the mutated record excepted (state the aborted load never
                  installed, overwritten on disk by defaults)
  key: exceptions out of the production setup and its spawned loader tasks; the document the
  coordinator's own saver (_async_save_ledger) writes.
Cases:
  tile_day / tile_sum / tile_count - a ledger price_tiles/<tile>/days row without that key
                                     (price_tiles.restore admits it; _within / published index it)
  report_sek       - ledger month_reports/<m>/lines/spot without "sek"  (stored_reports -> billed_total)
  report_line_list - ledger month_reports/<m>/lines/spot as [] (admitted: no leaf to refuse)
  control    - the healthy disk

Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/missing_key.py
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674:
  tile_*.setup_failed=2, report_*.load_raised=2, report_*.ledger_fields_lost=2, control all 0.
Perturbations (one line each, in an isolated worktree):
  price_tiles.py:restore  admit a day row only with its three keys:
     `isinstance(d, dict) and admit(...)` -> `isinstance(d, dict) and {"day", "sum", "count"} <= d.keys() and admit(...)`
     => tile_*.setup_failed 2 -> 0
  ledger.py:stored_reports  `if admit(key, core):` -> `if admit(key, core) and all(isinstance(v, dict)
     and "sek" in v for v in (core.get("lines") or {}).values()):`  => report_* 2/2 -> 0/0
Instrumented: heatpump_optimizer.__init__:async_setup_entry, coordinator:_async_load_ledger,
coordinator:_build_data_dict, price_tiles:restore/_within, ledger:stored_reports/billed_total.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio  # noqa: E402
import json  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

import store_fuzz as f  # noqa: E402
from harness import FakeEntry, ha_setup_entry, ha_stop  # noqa: E402


def _tile_day(doc):
    tile = next(iter(doc["price_tiles"].values()))
    tile["days"][1].pop("day")


def _tile_sum(doc):
    next(iter(doc["price_tiles"].values()))["days"][0].pop("sum")


def _tile_count(doc):
    next(iter(doc["price_tiles"].values()))["days"][0].pop("count")


def _report_sek(doc):
    rep = next(iter(doc["month_reports"].values()))
    next(iter(rep["lines"].values())).pop("sek")


def _report_line_list(doc):
    rep = next(iter(doc["month_reports"].values()))
    rep["lines"][next(iter(rep["lines"]))] = []


OWN = {"control": None, "tile_day": "price_tiles", "tile_sum": "price_tiles", "tile_count": "price_tiles",
       "report_sek": "month_reports", "report_line_list": "month_reports"}
CASES = {"control": None, "tile_day": _tile_day, "tile_sum": _tile_sum, "tile_count": _tile_count,
         "report_sek": _report_sek, "report_line_list": _report_line_list}


async def _ledger_after_boot1():
    """Boot, two refreshes, then the coordinator's own ledger save; the document it wrote."""
    hass = f.LoopHass()
    for eid, state in f.STATES.items():
        hass.states.set(eid, state)
    entry = FakeEntry(data=f.CFG, options=f.OPTIONS)
    try:
        await ha_setup_entry(f.integ, hass, entry)
    except Exception:  # noqa: BLE001 - measured by run_case; nothing to save
        return None
    await f._drain(hass)
    coord = entry.runtime_data
    for _ in range(2):
        await coord.async_refresh()
        await f._drain(hass)
    await coord._async_save_ledger()
    doc = json.loads(f.S._DISK[f.fb._disk_store_key("ledger")])
    ha_stop(hass)
    await f._drain(hass, 5.0)
    return doc


def main():
    seed = f.seed_disk()
    key = f.fb._disk_store_key("ledger")
    texts = {k: json.dumps(v) for k, v in seed.items()}
    f.SOLVE["real"] = True
    base = f.run_case(texts, restart=True)
    docs = {}
    for name, mut in CASES.items():
        doc = json.loads(texts[key])
        if mut:
            mut(doc)
        disk = dict(texts)
        disk[key] = json.dumps(doc)
        out = f.run_case(disk, restart=True)
        base_tasks = {(t[1], t[2]) for t in base["boot1"]["task_excs"] + base["boot2"]["task_excs"]}
        setup_failed = sum(bool(out[b]["setup_exc"]) for b in ("boot1", "boot2"))
        load_raised = sum(any((t[1], t[2]) not in base_tasks for t in out[b]["task_excs"]) for b in ("boot1", "boot2"))
        f.S._DISK.clear()
        f.S._DISK.update(disk)
        f.POOL["pool"] = ThreadPoolExecutor(2)
        try:
            docs[name] = asyncio.run(_ledger_after_boot1())
        finally:
            f.POOL["pool"].shutdown(wait=False)
        print(f"RESULT {name}.setup_failed={setup_failed} count  # {out['boot1']['setup_exc']}")
        print(f"RESULT {name}.load_raised={load_raised} count  # {[t for t in out['boot1']['task_excs'] if (t[1], t[2]) not in base_tasks][:2]}")
    ctrl = docs["control"] or {}
    for name in CASES:
        d = docs[name]
        lost = sorted(k for k in ctrl if d is None or d.get(k) != ctrl[k]) if name != "control" else []
        if name != "control" and d is not None:
            lost = [k for k in lost if k != OWN[name]]  # the field holding the mutated record itself
        print(f"RESULT {name}.ledger_fields_lost={len(lost) if d is not None else -1} count  # {lost}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
