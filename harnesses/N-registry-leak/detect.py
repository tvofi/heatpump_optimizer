#!/usr/bin/env python3
"""N-registry-leak detector (D14, R12 slice 1).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-registry-leak/detect.py --repo . [--config basic|dhw|both]

Property: after an entry's unload (Home Assistant's order: async_unload_entry, then every async_on_unload
callback, then runtime_data deleted) no process-lifetime registry may still reach that entry's
coordinator -- not a module-level container of the package, and not a top-level hass.data slot.
Instrumented symbols: heatpump_optimizer.async_setup_entry / async_unload_entry (through
tests/harness.py ha_setup_entry / ha_unload_entry) and one coordinator.async_refresh cycle, run for real.
Seam  = every module-level mutable container (dict, set, list, deque, defaultdict, OrderedDict,
        WeakKeyDictionary, WeakValueDictionary, WeakSet) bound in a package module, deduplicated by object
        identity and attributed to the module whose AST assigns it, plus every top-level hass.data key.
Count key: instance = a seam from which the torn-down coordinator object is still reachable through
        STRONG references (gc.get_referents BFS; weak references are not followed, module dicts, classes and
        modules are not entered) after gc.collect(). guarded = it is not. The key is the coordinator's
        reachability, which only an honest fix (drop the entry, or stop the value reaching the key) moves.
Also prints RESULT coordinator_collected=<0|1> per config (1 = the weakref to the coordinator died).
Expected at baseline 20d2f3a9e5: see the finding. Tolerance 0 (a count).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import asyncio
import collections
import gc
import logging
import sys
import tempfile
import types
import weakref
from datetime import timedelta
from pathlib import Path

CONTAINERS = (dict, set, list, collections.deque, weakref.WeakKeyDictionary, weakref.WeakValueDictionary,
              weakref.WeakSet)


def assignments(pkg_dir: Path):
    """name -> [(module, lineno)] for module-level assignments of a name."""
    out = collections.defaultdict(list)
    for p in sorted(pkg_dir.glob("*.py")):
        tree = ast.parse(p.read_text(), str(p))
        for n in tree.body:
            targets = []
            if isinstance(n, ast.Assign):
                targets = [t for t in n.targets if isinstance(t, ast.Name)]
            elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None:
                targets = [n.target]
            for t in targets:
                out[t.id].append((p.stem, n.lineno))
    return out


def reaches(root, target, budget=300000):
    seen = {id(root)}
    stack = [root]
    skip_ids = set()
    for m in list(sys.modules.values()):
        try:
            skip_ids.add(id(vars(m)))
        except TypeError:
            pass
    n = 0
    while stack:
        o = stack.pop()
        n += 1
        if n > budget:
            return None
        for r in gc.get_referents(o):
            if r is target:
                return True
            if id(r) in seen or id(r) in skip_ids:
                continue
            if isinstance(r, (types.ModuleType, type, weakref.ReferenceType, types.FrameType)):
                continue
            if isinstance(r, (str, bytes, int, float, bool, type(None))):
                continue
            seen.add(id(r))
            stack.append(r)
    return False


def run(config_name, repo: Path):
    from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
    import heatpump_optimizer as integration
    from heatpump_optimizer import const
    from homeassistant.util import dt as dt_util

    hass = FakeHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)}
        for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set("switch.hp", FakeState("on"))
    data = {"price_source": "entity", "price_entity": "sensor.prices",
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}
    if config_name == "dhw":
        data[const.CONF_DHW_TANK_VOLUME] = 180.0
    entry = FakeEntry(data=data, entry_id=f"leak_{config_name}")

    async def cycle():
        assert await ha_setup_entry(integration, hass, entry)
        coord = entry.runtime_data
        await coord.async_refresh()
        ref = weakref.ref(coord)
        del coord
        assert await ha_unload_entry(integration, hass, entry)
        return ref

    ref = asyncio.run(cycle())
    gc.collect()
    coord = ref()
    return coord, hass, ref


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--config", default="both", choices=("basic", "dhw", "both"))
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    os.chdir(repo)
    sys.path.insert(0, str(repo / "tests"))
    logging.disable(logging.CRITICAL)
    tmp = tempfile.mkdtemp(prefix="nregleak_")
    os.environ.setdefault("HPO_PLANDATA", tmp)
    import harness  # noqa: F401  (puts the package on sys.path)
    pkg_dir = repo / "custom_components" / "heatpump_optimizer"
    assigned = assignments(pkg_dir)
    configs = ["basic", "dhw"] if a.config == "both" else [a.config]
    total_seams, inst_lines, guarded_lines = set(), {}, {}
    collected = {}
    for cfg in configs:
        coord, hass, ref = run(cfg, repo)
        collected[cfg] = int(coord is None)
        # enumerate module-level containers of every loaded package module
        objs = {}
        for name, mod in sorted(sys.modules.items()):
            if not name.startswith("heatpump_optimizer"):
                continue
            stem = name.split(".")[-1] if "." in name else "__init__"
            for attr, val in list(vars(mod).items()):
                if attr.startswith("__") or not isinstance(val, CONTAINERS):
                    continue
                locs = [loc for loc in assigned.get(attr, []) if loc[0] == stem]
                if not locs:
                    continue  # imported, not defined here
                objs.setdefault(id(val), (f"custom_components/heatpump_optimizer/{stem}.py:{locs[0][1]}", attr,
                                          type(val).__name__, val))
        seams = list(objs.values())
        for k in list(getattr(hass, "data", {}).keys()):
            seams.append((f"hass.data[{k!r}]", str(k), type(hass.data[k]).__name__, hass.data[k]))
        for loc, attr, tname, val in seams:
            key = f"{loc} {attr} ({tname})"
            total_seams.add(key)
            if coord is not None and reaches(val, coord):
                inst_lines.setdefault(key, []).append(cfg)
            else:
                guarded_lines.setdefault(key, []).append(cfg)
        del coord, hass
    for key in sorted(total_seams):
        if key in inst_lines:
            print(f"instance {key} reaches the unloaded coordinator [config={','.join(inst_lines[key])}]")
        else:
            print(f"guarded  {key}")
    for cfg in configs:
        print(f"RESULT coordinator_collected_{cfg}={collected[cfg]}")
    print(f"RESULT seams={len(total_seams)} instances={len(inst_lines)}")


if __name__ == "__main__":
    main()
