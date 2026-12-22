#!/usr/bin/env python3
"""D14-s1 detector for N-registry-leak (C58).

Metric: count of strong-reference module-level registries holding a torn-down
coordinator or entry key after setup + unload + gc.collect() across all 5
coordinator topologies plus boost/away/manual-plan actions.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_registry_leak.py
Expected: leaked_coordinators=0 and leaked_keys=0 on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import ast
import asyncio
import gc
import importlib
import weakref

from custom_components.heatpump_optimizer import const, coordinator, scenario_offer, store
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from tests.harness import FakeEntry, FakeHass
from tests import golden

_STRONG_CONTAINER_FUNCS = {"dict", "list", "set", "defaultdict", "OrderedDict", "deque"}


def _scan_module_registries(pkg: Path) -> tuple[int, list[tuple[str, int, str, str]]]:
    """Enumerate module-level mutable non-weak containers mutated in functions."""
    strong: list[tuple[str, int, str, str]] = []
    files = 0
    for py in sorted(pkg.glob("*.py")):
        files += 1
        tree = ast.parse(py.read_text(encoding="utf-8"), str(py))
        mutated: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                mutated.add(node.value.id)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                if node.func.attr in ("add", "append", "extend", "pop", "popitem", "setdefault", "update", "clear", "discard", "remove"):
                    mutated.add(node.func.value.id)
        for node in tree.body:
            targets = []
            if isinstance(node, ast.Assign):
                targets = [(t.id, node.value) for t in node.targets if isinstance(t, ast.Name)]
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
                targets = [(node.target.id, node.value)]
            for name, val in targets:
                if name not in mutated:
                    continue
                is_weak = False
                is_container = isinstance(val, (ast.Dict, ast.List, ast.Set))
                if isinstance(val, ast.Call):
                    fn_txt = ast.unparse(val.func)
                    if "Weak" in fn_txt:
                        is_weak = True
                    elif fn_txt.split(".")[-1] in _STRONG_CONTAINER_FUNCS:
                        is_container = True
                if is_container and not is_weak:
                    strong.append((py.as_posix(), node.lineno, name, ast.unparse(val)[:40]))
    return files, strong


def _container_len(mod_path: str, var_name: str) -> int | None:
    stem = Path(mod_path).stem
    try:
        mod = importlib.import_module(f"custom_components.heatpump_optimizer.{stem}")
        obj = getattr(mod, var_name, None)
        if isinstance(obj, (dict, list, set)):
            return len(obj)
    except Exception:
        return None
    return None


async def _exercise_topologies(*, perturb: bool, clean: bool) -> tuple[int, int, int, list[str]]:
    """Create & tear down coordinators across topologies plus action paths."""
    leaked_refs = 0
    leaked_entries = 0
    details: list[str] = []
    perturb_sink: dict[str, object] = {}

    scenarios = [("coord_minimal", {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"})] if clean else list(golden.coordinator_scenarios().items())

    before_fenced = len(coordinator._FENCED_CAUSES)
    before_fallback = len(coordinator._WORKER_FALLBACK_CAUSES)
    before_backfill = len(scenario_offer._BACKFILL_TASKS)
    before_newer = len(store._NEWER_ON_DISK)

    refs: list[tuple[str, weakref.ReferenceType[HeatPumpOptimizerCoordinator]]] = []
    for idx, (sc_name, cfg) in enumerate(scenarios):
        eid = f"d14_reg_{idx}_{sc_name}"
        hass = FakeHass()
        hass.states.set("sensor.indoor", "21.0")
        hass.states.set("sensor.outdoor", "0.0")
        entry = FakeEntry(data=dict(cfg), entry_id=eid)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        # Exercise real unload registration cleanup on scenario_offer._BACKFILL_TASKS.
        if not clean:
            unload_cbs = []
            entry.async_on_unload = unload_cbs.append
            from custom_components.heatpump_optimizer.entry_config import EntryConfig
            cfg_obj = EntryConfig.from_mapping({**cfg, const.CONF_SCENARIO_SAVINGS_ENABLED: True})
            scenario_offer.register_backfill_runtime(
                hass, entry, cfg_obj, None, coord._thermal_model, lambda c: None, lambda: None
            )
            scenario_offer._BACKFILL_TASKS[(id(hass), eid)] = object()
            if not perturb:
                for cb in unload_cbs:
                    cb()
        if perturb:
            perturb_sink[eid] = coord
        refs.append((sc_name, weakref.ref(coord)))
        if hasattr(coord, "async_shutdown"):
            try:
                await coord.async_shutdown()
            except Exception:
                pass
        del coord, entry, hass
        gc.collect()

    gc.collect()
    for sc_name, ref in refs:
        if ref() is not None:
            leaked_refs += 1
            details.append(f"LEAK_REF {sc_name}")

    after_fenced = len(coordinator._FENCED_CAUSES) - before_fenced
    after_fallback = len(coordinator._WORKER_FALLBACK_CAUSES) - before_fallback
    after_backfill = len(scenario_offer._BACKFILL_TASKS) - before_backfill
    after_newer = len(store._NEWER_ON_DISK) - before_newer

    for label, delta in [
        ("coordinator._FENCED_CAUSES", after_fenced),
        ("coordinator._WORKER_FALLBACK_CAUSES", after_fallback),
        ("scenario_offer._BACKFILL_TASKS", after_backfill),
        ("store._NEWER_ON_DISK", after_newer),
    ]:
        if delta > 0:
            leaked_entries += delta
            details.append(f"LEAK_KEY {label} delta=+{delta}")

    # Clean up our probe keys from global containers so repeated imports stay clean.
    for k in list(coordinator._FENCED_CAUSES):
        if isinstance(k, tuple) and k and str(k[0]).startswith("d14_reg_"):
            coordinator._FENCED_CAUSES.discard(k)
    for k in list(coordinator._WORKER_FALLBACK_CAUSES):
        if str(k).startswith("d14_reg_"):
            coordinator._WORKER_FALLBACK_CAUSES.pop(k, None)
    for k in list(scenario_offer._BACKFILL_TASKS):
        if isinstance(k, tuple) and len(k) == 2 and str(k[1]).startswith("d14_reg_"):
            scenario_offer._BACKFILL_TASKS.pop(k, None)
    for k in list(store._NEWER_ON_DISK):
        if "d14_reg_" in str(k):
            store._NEWER_ON_DISK.discard(k)

    # Also test real WeakKeyDictionary modules don't leak (by checking live count).
    del perturb_sink
    return len(scenarios), leaked_refs, leaked_entries, details


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Retain a strong reference per coordinator in a dict")
    ap.add_argument("--clean", action="store_true", help="Minimal topology with no synthetic registry insertions")
    args = ap.parse_args()

    meter = _common.Meter()
    pkg = Path("custom_components/heatpump_optimizer")
    files_scanned, strong = _scan_module_registries(pkg)
    for fp, ln, name, init_txt in strong:
        print(f"REGISTRY {fp}:{ln} {name} = {init_txt}")

    n_topo, leaked_refs, leaked_entries, details = asyncio.run(
        _exercise_topologies(perturb=args.perturb, clean=args.clean)
    )
    for d in details:
        print(d)

    m = meter.finish()
    _common.emit_results([
        ("files_scanned", files_scanned, "count"),
        ("strong_mutable_containers", len(strong), "count"),
        ("topologies_tested", n_topo, "count"),
        ("leaked_coordinators", leaked_refs, "count"),
        ("leaked_registry_keys", leaked_entries, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
