"""D1 step 2, upgrade line `scenario_offer.py:SCENARIO_OFFER_STORE_VERSION v1`.

The integration-wide offer store is not read by an entry's setup or cycle; its readers are the
flows' placeholder (external_offer_placeholder) and the startup offer
(async_maybe_offer_external_integration). Both are driven here, twice ("next cycle"), with the
external integration reported installed so the offer path runs whole.
Metric, over 200 seeded mutants (store_fuzz.mutate) of the healthy record plus the version arms
(saved at 2, at 0, load raising KeyError): escapes from the readers; WARNING+ records on the
second pass (a repeat); and `offer_spam` = mutants for which the offer issue is created although
the healthy record (declined) suppresses it -- informational: a corrupt record reads as
not-declined by design of _norm_offer.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/scenario_offer_fuzz.py
Expected: escape=0 at baseline.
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
import random  # noqa: E402

import common as C  # noqa: E402
from store_fuzz import mutate  # noqa: E402
from heatpump_optimizer import scenario_offer as so  # noqa: E402

KEY = f"{C.const.DOMAIN}_scenario_offer"


async def _installed(_hass):
    return True


so._external_installed = _installed


def drive(doc, version=None, raise_exc=None):
    C.st._DISK.clear(); C.st._VERSIONS.clear()
    if doc is not None:
        C.st._DISK[KEY] = json.dumps(doc)
    if version is not None:
        C.st._VERSIONS[KEY] = version
    orig = C.st.Store.async_load

    async def boom(self):
        if raise_exc is not None and self._key == KEY:
            raise raise_exc
        return await orig(self)
    C.st.Store.async_load = boom
    C.REC.recs.clear()
    hass = C.LoopHass()
    hass.config_entries.entries.append(C.FakeEntry(data=C.CONFIG, entry_id=C.ENTRY_ID))
    escapes, issues = [], []

    async def go():
        for p in ("p1", "p2"):
            C.REC.phase = p
            for call in (lambda: so.load_offer_state(hass), lambda: so.external_offer_placeholder(hass, {}),
                         lambda: so.async_maybe_offer_external_integration(hass)):
                try:
                    await call()
                except Exception as exc:  # noqa: BLE001
                    escapes.append(f"{p}:{type(exc).__name__}:{exc}")
    try:
        asyncio.run(go())
    finally:
        C.st.Store.async_load = orig
    from homeassistant.helpers import issue_registry as ir
    reg = getattr(ir, "_ISSUES", None) or getattr(ir, "ISSUES", None)
    w1 = {(n, t) for ph, lv, n, t, m in C.REC.recs if ph == "p1" and lv >= 30}
    w2 = {(n, t) for ph, lv, n, t, m in C.REC.recs if ph == "p2" and lv >= 30}
    offered = any("offer" in str(m).lower() and lv >= 10 for ph, lv, n, t, m in C.REC.recs) if reg is None else None
    return escapes, w1, w2, hass.data.get(so._CACHE_KEY)


def main() -> int:
    payloads = C.seed()
    healthy = payloads[KEY]
    e, w1, w2, cache = drive(healthy)
    print(f"control healthy: escapes={e} warn1={len(w1)} warn2={len(w2)} cache={cache}")
    tot = {"escape": 0, "repeat": 0, "reads_undeclined": 0}
    for i in range(200):
        m, ops = mutate(healthy, random.Random(4242 + i))
        e, w1, w2, cache = drive(m)
        tot["escape"] += bool(e)
        tot["repeat"] += bool(w1 & w2)
        tot["reads_undeclined"] += bool(cache and not cache.get("install_declined"))
        if e:
            print(f"escape i={i} ops={ops} {e[:2]}")
    for arm, kw in (("higher", {"version": 2}), ("lower", {"version": 0}),
                    ("envelope_keyerror", {"raise_exc": KeyError("version")})):
        e, w1, w2, cache = drive(healthy, **kw)
        print(f"{arm}: escapes={e} warn1={sorted(w1)[:1]} warn2={sorted(w2)[:1]} repeat={int(bool(w1 & w2))} cache={cache}")
    for k, v in tot.items():
        print(f"RESULT scenario_offer_{k}={v} mutants")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
