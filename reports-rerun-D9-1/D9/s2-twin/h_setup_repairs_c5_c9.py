#!/usr/bin/env python3
"""Measure dynamic retained bytes for device_prefill, name_match, prefill_offer, quick_setup, repairs (C5-C9, C18).

Metric: tracemalloc retained delta and module-global size growth between N=100 and N=500 repeated
invocations of setup and repair flows, plus JSON payload bytes of returned structures.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2-twin/h_setup_repairs_c5_c9.py --iters 500
Expected: delta ~0 B between warm-up and final snapshot (pure stateless flows); exact counts, provisional timing.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, 15 GiB RAM (shared cloud container).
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

import argparse
import asyncio
import gc
import json
import sys
import time
import tracemalloc
from collections.abc import Mapping
from pathlib import Path
from typing import Any

for _p in ("tests/hastub", "tests", "custom_components"):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return 0.0


def _mod_globals_size(mod: Any) -> int:
    total = 0
    seen: set[int] = set()

    def _walk(obj: Any) -> int:
        oid = id(obj)
        if oid in seen:
            return 0
        seen.add(oid)
        try:
            sz = sys.getsizeof(obj)
        except TypeError:
            sz = 0
        if isinstance(obj, (str, bytes, int, float, bool, type(None))):
            return sz
        if isinstance(obj, Mapping):
            for k, v in list(obj.items()):
                sz += _walk(k) + _walk(v)
        elif isinstance(obj, (list, tuple, set, frozenset)):
            for item in list(obj):
                sz += _walk(item)
        return sz

    for k, v in list(vars(mod).items()):
        if k.startswith("__"):
            continue
        if isinstance(v, (dict, list, set)):
            total += _walk(v)
    return total


def _make_records() -> list[Any]:
    from heatpump_optimizer.device_prefill import EntityRecord

    return [
        EntityRecord("tuya_heat_pump", "hp1_T4", "sensor.hp_outdoor", "Outdoor Temperature", device_class="temperature", unit="°C"),
        EntityRecord("tuya_heat_pump", "hp1_temp_current_f", "sensor.hp_tank", "DHW Tank Temperature", device_class="temperature", unit="°C"),
        EntityRecord("tuya_heat_pump", "hp1_temp_current", "sensor.hp_supply", "Outlet Water Temperature T1", device_class="temperature", unit="°C"),
        EntityRecord("tuya_heat_pump", "hp1_Tin", "sensor.hp_return", "Inlet Water Temperature", device_class="temperature", unit="°C"),
        EntityRecord("tuya_heat_pump", "hp1_night_mode", "switch.hp_night", "Night Mode"),
        EntityRecord("tuya_heat_pump", "hp1_DHWSET", "number.hp_dhwset", "DHW Setpoint", unit="°C"),
        EntityRecord("unknown_brand", "u_1", "sensor.pump_framledningstemperatur", "Framledningstemperatur", device_class="temperature", unit="°C"),
        EntityRecord("unknown_brand", "u_2", "sensor.pump_utomhustemperatur", "Utomhustemperatur", device_class="temperature", unit="°C"),
        EntityRecord("unknown_brand", "u_3", "sensor.pump_varmvattentemperatur", "Varmvattentemperatur", device_class="temperature", unit="°C"),
        EntityRecord("unknown_brand", "u_4", "sensor.pump_compressor_frequency", "Compressor Frequency", device_class="frequency", unit="Hz"),
    ]


def _run_module(label: str, mod: Any, fn: Any, iters: int, warmup: int) -> tuple[int, int, int]:
    gc.collect()
    tracemalloc.start()
    early_tm = late_tm = 0
    g_early = g_late = 0
    pay = 0
    for i in range(iters):
        res = fn(i)
        if i == warmup - 1:
            gc.collect()
            early_tm, _ = tracemalloc.get_traced_memory()
            g_early = _mod_globals_size(mod)
        elif i == iters - 1:
            pay = len(json.dumps(res, separators=(",", ":"), default=str).encode())
            gc.collect()
            late_tm, _ = tracemalloc.get_traced_memory()
            g_late = _mod_globals_size(mod)
    tracemalloc.stop()
    return late_tm - early_tm, g_late - g_early, pay


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--iters", type=int, default=500)
    ap.add_argument("--warmup", type=int, default=100)
    args = ap.parse_args()

    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import (
        device_prefill,
        name_match,
        prefill_offer,
        quick_setup,
        repairs,
    )

    records = _make_records()
    tuya_recs = [r for r in records if r.platform == "tuya_heat_pump"]
    fallback_recs = [r for r in records if r.platform == "unknown_brand"]
    devices = {"dev_tuya": tuya_recs, "dev_fb": fallback_recs}
    base_cfg = {"tibber_token": "x", "weather_entity": "weather.home"}
    questionnaire = {
        "building_structure": "timber_slab",
        "building_era": "1980_2005",
        "building_foundation": "none",
        "heated_area_m2": 150.0,
        "upper_floor_emitter": "radiators",
        "lower_floor_emitter": "floor",
    }

    p0, t0, sw0 = time.process_time(), time.thread_time(), _swapins()

    # C5: device_prefill
    def run_dp(i: int) -> Any:
        res = device_prefill.resolve_with_fallback(records)
        return device_prefill.disclaimer(res, {r.entity_id: r.original_name or "" for r in records})

    # C6: name_match
    def run_nm(i: int) -> Any:
        return [m._asdict() for m in name_match.matches(fallback_recs)]

    # C7: prefill_offer
    def run_po(i: int) -> Any:
        off = prefill_offer.offered(devices)
        return {k: list(v.roles.keys()) for k, v in off.items()}

    # C8: quick_setup
    def run_qs(i: int) -> Any:
        sub = {
            quick_setup.FIELD_TWO_ZONE: bool(i % 2),
            quick_setup.FIELD_BUFFER_TANK: bool((i // 2) % 2),
            quick_setup.FIELD_DHW_TANK: True,
            quick_setup.FIELD_WOOD_FURNACE: bool((i // 4) % 2),
            quick_setup.FIELD_WOOD_BUFFER_TANK: False,
            **questionnaire,
        }
        return quick_setup.reanswer(sub, base_cfg, questionnaire, lambda a, b: a == b)

    # C9: repairs (all 4 issue flows, show form + submit)
    hass = FakeHass()
    entry = FakeEntry(data=base_cfg, options={})
    hass.config_entries.async_entries = lambda domain=None: [entry]
    hass.config_entries.async_update_entry = lambda e, options=None, **kw: setattr(e, "options", options or {})

    async def _noop_reload(entry_id: str) -> bool:
        return True

    hass.config_entries.async_reload = _noop_reload
    hass.services.async_register("number", "set_value", lambda call: None)

    def run_rp(i: int) -> Any:
        async def _go() -> Any:
            f1 = await repairs.async_create_fix_flow(hass, repairs.ISSUE_DHW, {"entity_id": "number.dhw", "target": 50.0, "value": 50.0})
            f1.hass = hass
            f1.data = {"entity_id": "number.dhw", "target": 50.0, "value": 50.0}
            r1 = await f1.async_step_init(None)
            f2 = await repairs.async_create_fix_flow(hass, repairs.ISSUE_COMBI_STORE_LAYERED, {"entry_id": entry.entry_id})
            f2.hass = hass
            f2.data = {"entry_id": entry.entry_id}
            r2 = await f2.async_step_init(None)
            r2b = await f2.async_step_confirm({"combi_store": "layered"})
            f3 = await repairs.async_create_fix_flow(hass, "scenario_external_offer", {"entry_id": entry.entry_id})
            f3.hass = hass
            f3.data = {"entry_id": entry.entry_id}
            r3 = await f3.async_step_init(None)
            r3b = await f3.async_step_confirm({"offer_action": "decline"})
            return {"dhw": r1.get("type"), "combi": r2b.get("type"), "offer": r3b.get("type")}

        return asyncio.run(_go())

    results = [
        ("device_prefill", _run_module("device_prefill", device_prefill, run_dp, args.iters, args.warmup)),
        ("name_match", _run_module("name_match", name_match, run_nm, args.iters, args.warmup)),
        ("prefill_offer", _run_module("prefill_offer", prefill_offer, run_po, args.iters, args.warmup)),
        ("quick_setup", _run_module("quick_setup", quick_setup, run_qs, args.iters, args.warmup)),
        ("repairs", _run_module("repairs", repairs, run_rp, args.iters, args.warmup)),
    ]

    p_cpu, t_cpu = time.process_time() - p0, time.thread_time() - t0
    tf = p_cpu / t_cpu if t_cpu > 0 else 0.0
    print(f"RESULT iters={args.iters} count")
    print(f"RESULT warmup={args.warmup} count")
    for name, (tm_delta, g_delta, pay) in results:
        print(f"RESULT {name}_tm_delta={tm_delta} B")
        print(f"RESULT {name}_globals_delta={g_delta} B")
        print(f"RESULT {name}_payload={pay} B")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
