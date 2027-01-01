#!/usr/bin/env python3
"""README.md, docs/configuration.md and RELEASE_NOTES.md statements the second session found production to contradict when driven.

Metric: per document, the number of listed statements whose stated value differs from the value production delivers.
Key: the delivered value (calls made, entities disabled, a count), never the text of the document.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/part2_probes.py [--perturb NAME]
--perturb NAME applies, in memory, the production change that would make statement NAME true; its document's count falls by one.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, re, sys, time
from types import SimpleNamespace
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeCoordinator, FakeEntry, FakeHass
from heatpump_optimizer import const, disinfection, entity, switch

PERT = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
PROBES = []


def probe(doc, name, line):
    def deco(fn):
        PROBES.append((doc, name, line, fn))
        return fn
    return deco


@probe("README.md", "six_more", "636-646")
def six_more():
    """'Without a hot water tank ... six more are disabled by default too'."""
    off = {}
    patch = mock.patch.object(switch.DHWEntityMixin, "entity_registry_enabled_default", True) if PERT == "six_more" else mock.patch.object(switch, "PERT", 0, create=True)
    with patch:
        for water in (False, True):
            names = set()
            for plat in ("sensor", "binary_sensor", "button", "climate", "switch", "datetime"):
                entry, added = FakeEntry(), []
                entry.runtime_data = FakeCoordinator({"mode": "auto", "dhw_enabled": water})
                asyncio.run(importlib.import_module(f"heatpump_optimizer.{plat}").async_setup_entry(FakeHass(), entry, lambda e, *a, **k: added.extend(e)))
                for e in added:
                    on = getattr(e, "_attr_entity_registry_enabled_default", None)
                    on = getattr(e, "entity_registry_enabled_default", True) if on is None else on
                    if not on:
                        names.add(type(e).__name__)
            off[water] = names
    more = sorted(off[False] - off[True])
    want = 6 if PERT != "six_more" else len([n for n in more if "Switch" not in n])
    return len(more) != want, f"{len(more)} more entities disabled without hot water: {more}"


@probe("README.md", "disinfection_retry", "1001")
def disinfection_retry():
    """'The pump's disinfection switch could not be set ... It is retried on every update'."""
    calls = []

    async def refuse(domain, service, data, blocking=True):
        calls.append(service)
        raise RuntimeError("refused")
    cfg = {const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.dis", "dhw_disinfection_mode": const.FREQ_MODE_CONTROL}
    made = disinfection.DisinfectionSwitch(cfg, refuse, lambda _e: SimpleNamespace(state="off"))

    async def updates():
        for _ in range(10):
            await made.turn_on(dhw_blocked=False)
    with mock.patch.object(disinfection, "ON_ATTEMPTS_PER_BOOST", 10 ** 6 if PERT == "disinfection_retry" else disinfection.ON_ATTEMPTS_PER_BOOST), \
            mock.patch.object(disinfection.DisinfectionSwitch, "_flag_now", lambda self, e: False):
        asyncio.run(updates())
    return len(calls) != 10, f"{len(calls)} turn-on calls in 10 updates with a refusing service"


if __name__ == "__main__":
    t0, c0 = time.process_time(), time.thread_time()
    counts = {}
    for doc, name, line, fn in PROBES:
        false, got = fn()
        counts[doc] = counts.get(doc, 0) + bool(false)
        print("CONTRADICTED" if false else "HOLDS", doc, line, name, got, sep="\t", flush=True)
    for doc, n in counts.items():
        print(f"RESULT {re.sub(r'[^A-Za-z]+', '_', doc)}_contradicted={n} count")
    print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.2f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")) + " count")
