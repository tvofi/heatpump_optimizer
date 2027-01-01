#!/usr/bin/env python3
"""Measure NaN acceptance by tests/hastub NumberSelector and downstream config_flow/zone_flow validators.

Metric: count of NumberSelector fields across config_flow, options_flow (all-features), and zone_flow accepting 'nan' / float('nan'), plus flow submits persisting NaN.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_nan_numeric_stub.py
Expected: nan_accepted_fields=175 count (out of 175), nan_persisted_flows=5 count, vol_range_rejects_nan=1 count; perturbation moves nan_accepted_fields to 0 and nan_persisted_flows to 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
Key: schema validation return value on 'nan' / float('nan') and stored entry/draft value on submit; upstream HA core helpers/selector.py is not installed here, so comparison is against voluptuous.Range in the CI venv.
"""
from __future__ import annotations

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import asyncio
import inspect
import math
import sys
import time
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.getcwd())

import voluptuous as vol
from homeassistant.helpers import selector

from custom_components.heatpump_optimizer import config_flow, const, zone_flow
from tests.harness import FakeEntry, FakeHass


def _stats() -> tuple[float, int]:
    load1 = os.getloadavg()[0]
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        swapins = 0
    return load1, swapins


def _extract_fields(schema) -> list[tuple[str, selector.NumberSelector]]:
    if schema is None or not hasattr(schema, "schema"):
        return []
    out = []
    for marker, widget in schema.schema.items():
        inner = getattr(widget, "schema", None)
        if inner is not None and hasattr(inner, "schema"):
            out.extend(_extract_fields(inner))
        elif isinstance(widget, selector.NumberSelector):
            out.append((str(getattr(marker, "schema", marker)), widget))
    return out


async def _run_sweep() -> tuple[int, int, int]:
    hass = FakeHass({"weather.home": {"state": "cloudy", "attributes": {}}})
    hass.config.language = "en"
    entry = FakeEntry(
        data={
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
            const.CONF_PRICE_ENTITY: "sensor.price",
            const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp",
            const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
            const.CONF_SPACE_SETPOINT_ENTITY: "number.flow",
            const.CONF_SPACE_SETPOINT_UNIT: "flow",
            const.CONF_COP_ENTITY: "sensor.cop",
            const.CONF_HEAT_CURVE_TARGET_KIND: const.HEAT_CURVE_KIND_PERSISTENT,
            const.CONF_MIXING_VALVE_MODE: "smart_write",
            const.CONF_WOOD_FURNACE_ENABLED: True,
            const.CONF_HYBRID_SOURCE_ENABLED: True,
            const.CONF_DHW_ENABLED: True,
            const.CONF_DHW_WINDOWS_BY_DAY: True,
            const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
            "room_source_a_kind": "wood_stove",
            "room_source_b_kind": "direct_electric",
        },
        options={},
    )
    hass.config_entries.entries = [entry]

    selectors: list[tuple[str, selector.NumberSelector]] = []
    for step_name in sorted(n.removeprefix("async_step_") for n, _ in inspect.getmembers(config_flow.HeatPumpOptimizerConfigFlow) if n.startswith("async_step_")):
        cf = config_flow.HeatPumpOptimizerConfigFlow()
        cf.hass = hass
        cf.context = {"source": "user"}
        if step_name == "quick_setup":
            cf._quick_path = True
        if step_name == "zone_group":
            cf._zone_editor = zone_flow._SetupEditor(cf)
            cf._zone_editor.draft = ()
        res = await getattr(cf, f"async_step_{step_name}")(None)
        if isinstance(res, dict) and res.get("type") == "form":
            selectors.extend((f"cfg.{step_name}.{k}", w) for k, w in _extract_fields(res.get("data_schema")))

    for step_name in sorted(n.removeprefix("async_step_") for n, _ in inspect.getmembers(config_flow.HeatPumpOptimizerOptionsFlow) if n.startswith("async_step_")):
        if step_name == "setup_check":
            continue
        of = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        of.hass = hass
        if step_name == "zone_group":
            of._zone_editor = zone_flow._OptionsEditor(of)
            of._zone_editor.draft = ()
        res = await getattr(of, f"async_step_{step_name}")(None)
        if isinstance(res, dict) and res.get("type") == "form":
            selectors.extend((f"opt.{step_name}.{k}", w) for k, w in _extract_fields(res.get("data_schema")))

    accepted = 0
    for _name, w in selectors:
        try:
            out = w("nan")
            if math.isnan(out):
                accepted += 1
        except Exception:
            pass

    # Submit NaN to 5 flow validators
    persisted = 0
    cf_t = config_flow.HeatPumpOptimizerConfigFlow()
    cf_t.hass, cf_t.context = hass, {"source": "user"}
    f_t = await cf_t.async_step_temperature(None)
    try:
        v = f_t["data_schema"]({const.CONF_TARGET_TEMP: float("nan"), const.CONF_MIN_TEMP: float("nan"), const.CONF_NIGHT_MIN_OFFSET: 1.0, const.CONF_MAX_TEMP: 24.0, const.CONF_COMFORT_TEMP_DAY: 21.0, const.CONF_COMFORT_TEMP_NIGHT: 19.0, const.CONF_DAY_START_HOUR: 7, const.CONF_DAY_END_HOUR: 22})
        await cf_t.async_step_temperature(v)
        if math.isnan(cf_t._data.get(const.CONF_TARGET_TEMP, 0.0)):
            persisted += 1
    except Exception:
        pass

    cf_b = config_flow.HeatPumpOptimizerConfigFlow()
    cf_b.hass, cf_b.context = hass, {"source": "user"}
    f_b = await cf_b.async_step_building_extras(None)
    try:
        v = f_b["data_schema"]({const.CONF_HEAT_PUMP_COP_NOMINAL: "nan", const.CONF_HEAT_PUMP_MAX_POWER: "nan", const.CONF_HEAT_PUMP_MIN_POWER: "nan"})
        await cf_b.async_step_building_extras(v)
        if math.isnan(cf_b._data.get(const.CONF_HEAT_PUMP_MAX_POWER, 0.0)):
            persisted += 1
    except Exception:
        pass

    cf_d = config_flow.HeatPumpOptimizerConfigFlow()
    cf_d.hass, cf_d.context = hass, {"source": "user"}
    f_d = await cf_d.async_step_dhw(None)
    try:
        v = f_d["data_schema"]({const.CONF_DHW_ENABLED: True, const.CONF_DHW_MIN_TEMP: "nan", const.CONF_DHW_SETPOINT: 55.0})
        await cf_d.async_step_dhw(v)
        if math.isnan(cf_d._data.get(const.CONF_DHW_MIN_TEMP, 0.0)):
            persisted += 1
    except Exception:
        pass

    e_tm = FakeEntry(data={const.CONF_WEATHER_ENTITY: "weather.home"}, options={})
    of_tm = config_flow.HeatPumpOptimizerOptionsFlow(e_tm)
    of_tm.hass = hass
    f_tm = await of_tm.async_step_thermal_model(None)
    try:
        v = f_tm["data_schema"]({const.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: "nan", const.CONF_HEAT_PUMP_MIN_POWER: "nan"})
        await of_tm.async_step_thermal_model(v)
        if math.isnan(e_tm.options.get(const.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE, 0.0)):
            persisted += 1
    except Exception:
        pass

    cf_z = config_flow.HeatPumpOptimizerConfigFlow()
    cf_z.hass, cf_z.context = hass, {"source": "user"}
    cf_z._zone_editor = zone_flow._SetupEditor(cf_z)
    cf_z._zone_editor.draft = ()
    f_z = await cf_z.async_step_zone_group(None)
    try:
        v = f_z["data_schema"]({"zone_label": "Upstairs", "zone_emitter": "direct", "zone_area_m2": "nan", "zone_loss_factor": "nan"})
        await cf_z.async_step_zone_group(v)
        if cf_z._zone_editor.draft and math.isnan(cf_z._zone_editor.draft[0].area_m2):
            persisted += 1
    except Exception:
        pass

    return len(selectors), accepted, persisted


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    vol_rejects = 0
    try:
        vol.All(vol.Coerce(float), vol.Range(min=0, max=10))(float("nan"))
    except vol.Invalid:
        vol_rejects = 1

    total, accepted, persisted = asyncio.run(_run_sweep())

    orig_call = selector.NumberSelector.__call__

    def _finite_call(self, value):
        out = orig_call(self, value)
        if not math.isfinite(out):
            raise ValueError(f"expected finite number, got {out!r}")
        return out

    with mock.patch.object(selector.NumberSelector, "__call__", _finite_call):
        _, p_accepted, p_persisted = asyncio.run(_run_sweep())

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    load1, swapins = _stats()
    print(f"RESULT vol_range_rejects_nan={vol_rejects} count")
    print(f"RESULT number_selectors_total={total} count")
    print(f"RESULT nan_accepted_fields={accepted} count")
    print(f"RESULT nan_persisted_flows={persisted} count")
    print(f"RESULT perturbed_nan_accepted_fields={p_accepted} count")
    print(f"RESULT perturbed_nan_persisted_flows={p_persisted} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
