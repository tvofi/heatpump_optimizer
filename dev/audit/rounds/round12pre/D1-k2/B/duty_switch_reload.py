"""D1 step 2, upgrade line `duty_switch.py:STORE_VERSION v1`: an unreadable duty-switch record
is re-read, and re-reported, on every arbiter pass and never starts afresh.

Metric: after a full entry setup (background first solve) plus PASSES further arbiter passes
(pump_arbiter.apply, the 1-minute tick's body), for a duty_switch document that (a) carries a
newer version than STORE_VERSION, (b) whose load raises (a store envelope Home Assistant cannot
read: KeyError('version')), (c) the healthy record (null control):
  loads     Store.async_load calls on the duty_switch key
  warnings  WARNING records "no migration reads it" naming the duty_switch key
  loaded    duty_switch._RECORDS[coord].loaded at the end (1 = the learner runs)
Count key: the production store's own load calls, log records, and the record's loaded flag.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/duty_switch_reload.py [--perturb]
Expected at baseline: (a) loads == warnings == passes+setup passes (grows with PASSES), loaded=0;
  (b) loads grows with PASSES, loaded=0; (c) loads=1 loaded=1.
Perturbation (--perturb, in memory): duty_switch._load starts the learner afresh on a failed
read (rec.learner, rec.loaded = DutySwitchLearner(), True), as room_record._load does.
  Expected: (a) loads=1 warnings=1 loaded=1; (b) loads=1 loaded=1.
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
import json  # noqa: E402

import common as C  # noqa: E402
from heatpump_optimizer import duty_switch, pump_arbiter  # noqa: E402

PASSES = 10
KEY = C.PFX + "duty_switch"


async def _fixed_load(rec):
    if not rec.loaded:
        try:
            raw = await rec.store.async_load()
        except Exception:  # noqa: BLE001
            raw = None
        rec.learner, rec.loaded = duty_switch.DutySwitchLearner.from_record(raw), True
    return True


def main() -> int:
    if "--perturb" in sys.argv:
        duty_switch._load = _fixed_load
    payloads = C.seed()
    orig = C.st.Store.async_load
    for arm in ("newer", "raises", "healthy"):
        loads = {"n": 0}

        async def counting(self, _arm=arm):
            if self._key == KEY:
                loads["n"] += 1
                if _arm == "raises":
                    raise KeyError("version")
            return await orig(self)
        C.st.Store.async_load = counting
        # run setup + one cycle, then PASSES arbiter passes inside the same loop
        disk = {k: json.dumps(v) for k, v in payloads.items()}
        versions = {KEY: 2} if arm == "newer" else {}

        async def go():
            C.st._DISK.clear(); C.st._VERSIONS.clear()
            C.st._DISK.update(disk); C.st._VERSIONS.update(versions)
            C.REC.recs.clear()
            hass = C.LoopHass(); C.seed_states(hass)
            entry = C.FakeEntry(data=C.CONFIG, options=C.OPTIONS, entry_id=C.ENTRY_ID)
            C.REC.phase = "setup"
            await C.ha_setup_entry(C.integration, hass, entry)
            await hass.settle("setup")
            coord = entry.runtime_data
            C.REC.phase = "passes"
            for _ in range(PASSES):
                await pump_arbiter.apply(coord)
            await hass.settle("passes")
            rec = duty_switch._RECORDS.get(coord)
            loaded = bool(rec is not None and rec.loaded)
            await C.ha_unload_entry(C.integration, hass, entry)
            await hass.settle("unload")
            return loaded, hass.errors
        try:
            loaded, errors = asyncio.run(go())
        finally:
            C.st.Store.async_load = orig
        warnings = sum(1 for ph, lv, n, t, m in C.REC.recs
                       if lv >= 30 and "no migration reads it" in t and KEY in m)
        print(f"RESULT {arm}_loads={loads['n']} calls")
        print(f"RESULT {arm}_warnings={warnings} records")
        print(f"RESULT {arm}_loaded={int(loaded)} flag")
        if errors:
            print(f"task errors: {errors}")
    print(f"RESULT passes={PASSES} passes")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
