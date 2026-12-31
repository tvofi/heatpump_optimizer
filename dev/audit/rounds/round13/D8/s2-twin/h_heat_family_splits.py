#!/usr/bin/env python3
"""D8-s2-71: Declared heat family splits in full-name, object_id, and custom-title sorts.

Metric: Total split (ordering, language) rows of declared families across the 6 full
        "<device> <entity>" name sorts, 6 custom-title ("Basement Pump") shown-name sorts,
        and 1 cross-platform object_id sort.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s2-twin/h_heat_family_splits.py
Expected: total_splits=13 (full=6, custom_title=6, object_id=1); perturbed_splits=0;
          null_control_default_shown_splits=0 (tolerance: exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14.7
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio
import importlib
import json
import pathlib
import sys
import time
from collections import defaultdict
from unittest import mock

_ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(_ROOT / "custom_components"))
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "tools" / "audit"))

import golden
from archscore.metrics.family_splits import COLLATION, runs
from harness import FakeEntry, FakeHass
from heatpump_optimizer import const, entity as hpo_entity, pump_arbiter
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator


def _swapins() -> int:
    try:
        for line in pathlib.Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


async def _collect(title: str | None = None):
    cfg = dict(golden.coordinator_scenarios()["coord_all_features"])
    cfg.update(
        {
            const.CONF_HYBRID_SOURCE_ENABLED: True,
            const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1", "sensor.room2"],
            const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
            const.CONF_PUMP_DUTY_MODE: pump_arbiter.DUTY_CONTROL,
            const.CONF_UPPER_EMITTER: const.EMITTER_FLOOR,
            const.CONF_LOWER_EMITTER: const.EMITTER_FLOOR,
        }
    )
    hass = FakeHass()
    entry = FakeEntry(data=cfg, entry_id="audit_entry")
    if title is not None:
        entry.title = title
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    out = []
    for plat in ("binary_sensor", "button", "climate", "datetime", "sensor", "switch"):
        mod = importlib.import_module(f"heatpump_optimizer.{plat}")
        ents = []
        await mod.async_setup_entry(
            hass, entry, lambda es, update_before_add=False, _e=ents: _e.extend(es)
        )
        for ent in ents:
            out.append((plat, ent))
    return out, coord


def _measure(ents, custom_dev_name: str, tr: dict, langs: list[str]) -> dict[str, int]:
    fam_map: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for plat, ent in ents:
        tk = ent._attr_translation_key
        tok = const.ENTITY_FAMILY_OVERRIDES.get(tk, tk.split("_")[0])
        fam_map[tok].add((plat, tk))
    decl_fams = {t: m for t, m in fam_map.items() if len(m) >= 2}

    def _count_splits(order: list[tuple[str, str]]) -> tuple[int, dict[str, int]]:
        n = 0
        interlopers: dict[str, int] = {}
        for tok, members in sorted(decl_fams.items()):
            rn = runs(order, members)
            if rn > 1:
                n += 1
                pos = [i for i, x in enumerate(order) if x in members]
                interlopers[tok] = pos[-1] - pos[0] + 1 - len(pos)
        return n, interlopers

    full_splits = 0
    custom_splits = 0
    default_shown_splits = 0
    full_interlopers = {}
    custom_interlopers = {}
    for lang in langs:
        dev = tr[lang]["device"]["heat_pump_optimizer"]["name"]
        order_full = [
            (p, e._attr_translation_key)
            for p, e in sorted(
                ents,
                key=lambda pe: COLLATION[lang](
                    dev if pe[0] == "climate" else f"{dev} {tr[lang]['entity'][pe[0]][pe[1]._attr_translation_key]['name']}"
                ),
            )
        ]
        n_full, il_full = _count_splits(order_full)
        full_splits += n_full
        if il_full:
            full_interlopers[lang] = il_full

        order_custom = [
            (p, e._attr_translation_key)
            for p, e in sorted(
                ents,
                key=lambda pe: COLLATION[lang](
                    custom_dev_name
                    if pe[0] == "climate"
                    else tr[lang]["entity"][pe[0]][pe[1]._attr_translation_key]["name"]
                ),
            )
        ]
        n_cust, il_cust = _count_splits(order_custom)
        custom_splits += n_cust
        if il_cust:
            custom_interlopers[lang] = il_cust

        order_def = [
            (p, e._attr_translation_key)
            for p, e in sorted(
                ents,
                key=lambda pe: COLLATION[lang](
                    dev if pe[0] == "climate" else tr[lang]["entity"][pe[0]][pe[1]._attr_translation_key]["name"]
                ),
            )
        ]
        n_def, _ = _count_splits(order_def)
        default_shown_splits += n_def

    order_oid = [
        (p, e._attr_translation_key)
        for p, e in sorted(ents, key=lambda pe: pe[1].entity_id.split(".", 1)[1])
    ]
    oid_splits, oid_interlopers = _count_splits(order_oid)

    return {
        "total_splits": full_splits + custom_splits + oid_splits,
        "full_splits": full_splits,
        "custom_title_splits": custom_splits,
        "object_id_splits": oid_splits,
        "default_shown_splits": default_shown_splits,
        "object_id_interlopers_heat": oid_interlopers.get("heat", 0),
        "full_interlopers_en_heat": full_interlopers.get("en", {}).get("heat", 0),
        "full_interlopers_sv_heat": full_interlopers.get("sv", {}).get("heat", 0),
        "custom_interlopers_en_heat": custom_interlopers.get("en", {}).get("heat", 0),
        "custom_interlopers_sv_heat": custom_interlopers.get("sv", {}).get("heat", 0),
    }


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    pkg = _ROOT / "custom_components" / "heatpump_optimizer"
    langs = sorted(p.stem for p in (pkg / "translations").glob("*.json"))
    tr = {l: json.loads((pkg / "translations" / f"{l}.json").read_text()) for l in langs}

    ents, _coord_default = asyncio.run(_collect(title=None))
    custom_dev_name = hpo_entity.device_naming("Basement Pump")["name"]

    base = _measure(ents, custom_dev_name, tr, langs)
    with mock.patch.dict(const.ENTITY_FAMILY_OVERRIDES, {"heat_pump_optimizer": "climate"}):
        pert = _measure(ents, custom_dev_name, tr, langs)

    print(f"RESULT total_splits={base['total_splits']} splits")
    print(f"RESULT full_splits={base['full_splits']} splits")
    print(f"RESULT custom_title_splits={base['custom_title_splits']} splits")
    print(f"RESULT object_id_splits={base['object_id_splits']} splits")
    print(f"RESULT full_interlopers_en_heat={base['full_interlopers_en_heat']} entities")
    print(f"RESULT full_interlopers_sv_heat={base['full_interlopers_sv_heat']} entities")
    print(f"RESULT custom_interlopers_en_heat={base['custom_interlopers_en_heat']} entities")
    print(f"RESULT custom_interlopers_sv_heat={base['custom_interlopers_sv_heat']} entities")
    print(f"RESULT object_id_interlopers_heat={base['object_id_interlopers_heat']} entities")
    print(f"RESULT null_control_default_shown_splits={base['default_shown_splits']} splits")
    print(f"RESULT perturbed_total_splits={pert['total_splits']} splits")

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    tf = round(t_proc / t_thr, 4) if t_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={_swapins() - sw0} count")


if __name__ == "__main__":
    main()
