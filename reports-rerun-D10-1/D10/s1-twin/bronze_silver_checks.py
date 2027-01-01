#!/usr/bin/env python3
"""Bronze and Silver quality-scale rule checks for D10-s1-twin.

Metric definition: rule-level violation counts across Home Assistant's Bronze (20) and Silver (10) integration quality-scale rules at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s1-twin/bronze_silver_checks.py [--perturb <name>]
Expected (baseline, exact): appropriate_polling_flow_fields=2, config_flow_name_field_present=1, required_price_entity_in_options=1, reauth_accepts_other_account=1, reauth_context_fallback_wrong_entry=1, action_setup_shape_violations=3, unpinned_manifest_requirements=2, redundant_platform_in_unique_id=2, swallowed_climate_displace_exceptions=1, non_connection_settings_in_data=0, d10_s2_01_reconfigure_lost_edit=0, threadpoolctl_in_manifest=0
Perturbations (--perturb): appropriate-polling, config-flow-name, price-entity-data, reauth-mismatch, action-setup-shape, manifest-exact-pins, unique-id-strip, climate-raise
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container (4 vCPU, Python 3.14.7)
"""
from __future__ import annotations

import os

# Thread pin before any numpy/scipy import (harness contract).
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import ast
import asyncio
import inspect
import json
import logging
import pathlib
import re
import struct
import sys
import time
from typing import Any
from unittest.mock import AsyncMock, patch

sys.path.insert(0, ".")

import yaml
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import AbortFlow
from homeassistant.exceptions import HomeAssistantError

import custom_components.heatpump_optimizer as pkg
from custom_components.heatpump_optimizer import (
    binary_sensor,
    button,
    climate,
    config_flow as cf,
    const,
    datetime as dt_platform,
    entry_config,
    sensor,
    services,
    switch,
)
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from custom_components.heatpump_optimizer.entity import HeatPumpOptimizerEntity
from tests.harness import FakeEntry, FakeHass, FakeState

PKG = pathlib.Path("custom_components/heatpump_optimizer")
PLATFORMS = (
    ("sensor", sensor),
    ("binary_sensor", binary_sensor),
    ("button", button),
    ("climate", climate),
    ("switch", switch),
    ("datetime", dt_platform),
)


def _read_swapins() -> int:
    try:
        for line in pathlib.Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return -1


def _schema_keys(schema: Any) -> set[str]:
    if schema is None or not hasattr(schema, "schema"):
        return set()
    return {str(getattr(k, "schema", k)) for k in schema.schema}


def _extract_tier_rules(qs_text: str) -> dict[str, list[str]]:
    tier = ""
    tiers: dict[str, list[str]] = {}
    for line in qs_text.splitlines():
        m = re.match(r"\s*#\s*(Bronze|Silver|Gold|Platinum)\b", line)
        if m:
            tier = m.group(1).lower()
            continue
        m2 = re.match(r"^  ([a-z0-9-]+):", line)
        if m2 and tier:
            tiers.setdefault(tier, []).append(m2.group(1))
    return tiers


async def _collect_entities(hass: FakeHass, entry: FakeEntry) -> list[tuple[str, Any]]:
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    created: list[tuple[str, Any]] = []
    for pname, mod in PLATFORMS:
        bucket: list[Any] = []
        await mod.async_setup_entry(hass, entry, bucket.extend)
        for ent in bucket:
            created.append((pname, ent))
    return created


async def run_checks(perturb: str | None) -> dict[str, int | float | str]:
    results: dict[str, int | float | str] = {}

    # 0. quality_scale.yaml tier counts
    qs_text = (PKG / "quality_scale.yaml").read_text()
    tiers = _extract_tier_rules(qs_text)
    results["qs_bronze_rules"] = len(tiers.get("bronze", []))
    results["qs_silver_rules"] = len(tiers.get("silver", []))
    results["qs_total_rules"] = sum(len(v) for v in tiers.values())

    # 1. appropriate-polling: optimization_interval exposed in config + options flows
    opt_fields = cf._OPTION_FIELDS
    if perturb == "appropriate-polling":
        opt_fields = tuple(r for r in opt_fields if r.key != const.CONF_OPTIMIZATION_INTERVAL)
    with patch.object(cf, "_OPTION_FIELDS", opt_fields):
        hass = FakeHass()
        flow = cf.HeatPumpOptimizerConfigFlow()
        flow.hass = hass
        flow.context = {"source": "user"}
        orig_wizard = cf._wizard_fields
        if perturb == "appropriate-polling":
            def _no_interval_wizard(marker: Any, defaults: dict[str, Any], current: dict[str, Any]) -> dict[Any, Any]:
                filtered = {k: v for k, v in defaults.items() if k != const.CONF_OPTIMIZATION_INTERVAL}
                return orig_wizard(marker, filtered, current)
            patch_ctx = patch.object(cf, "_wizard_fields", _no_interval_wizard)
        else:
            patch_ctx = patch.object(cf, "_wizard_fields", orig_wizard)
        with patch_ctx:
            thermal_form = await flow.async_step_thermal()
        in_config_thermal = int(const.CONF_OPTIMIZATION_INTERVAL in _schema_keys(thermal_form.get("data_schema")))
        in_options_tuning = int(any(r.step == "tuning" and r.key == const.CONF_OPTIMIZATION_INTERVAL for r in cf._OPTION_FIELDS))
    results["appropriate_polling_flow_fields"] = in_config_thermal + in_options_tuning

    # Confirm optimization_interval feeds coordinator.update_interval
    hass_p = FakeHass()
    entry_p = FakeEntry(
        entry_id="poll1",
        data={"name": "HP", "price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"},
        options={const.CONF_OPTIMIZATION_INTERVAL: 45},
    )
    coord_p = HeatPumpOptimizerCoordinator(hass_p, entry_p)
    results["coordinator_update_interval_follows_option"] = int(coord_p.update_interval.total_seconds() == 45 * 60)

    # 2. config-flow: CONF_NAME asked in user step
    orig_creds = cf._user_credentials_fields
    if perturb == "config-flow-name":
        def _no_name_creds() -> dict[Any, Any]:
            return {k: v for k, v in orig_creds().items() if str(getattr(k, "schema", k)) != CONF_NAME}
        creds_ctx = patch.object(cf, "_user_credentials_fields", _no_name_creds)
    else:
        creds_ctx = patch.object(cf, "_user_credentials_fields", orig_creds)
    with creds_ctx:
        hass_n = FakeHass()
        flow_n = cf.HeatPumpOptimizerConfigFlow()
        flow_n.hass = hass_n
        flow_n.context = {"source": "user"}
        user_form = await flow_n.async_step_user()
    results["config_flow_name_field_present"] = int(CONF_NAME in _schema_keys(user_form.get("data_schema")))

    # 3. config-flow: required price_entity stored in entry.options vs entry.data
    data_only = entry_config.DATA_ONLY
    if perturb == "price-entity-data":
        data_only = entry_config.DATA_ONLY | {const.CONF_PRICE_ENTITY}
    with patch.object(entry_config, "DATA_ONLY", data_only):
        hass_pe = FakeHass()
        hass_pe.states.set("sensor.nordpool", FakeState("0.5", attributes={"raw_today": [{"value": 0.5}] * 24}))
        flow_pe = cf.HeatPumpOptimizerConfigFlow()
        flow_pe.hass = hass_pe
        flow_pe.context = {"source": "user"}
        with patch.object(cf, "price_entity_error", return_value=None):
            await flow_pe.async_step_user({"name": "HP", "price_source": const.PRICE_SOURCE_ENTITY, "weather_entity": "weather.home"})
            await flow_pe.async_step_price_sensor({const.CONF_PRICE_ENTITY: "sensor.nordpool"})
            await flow_pe.async_step_user_sensors({})
            res_pe = await flow_pe.async_step_setup_overview({})
    results["required_price_entity_in_options"] = int(
        const.CONF_PRICE_ENTITY in (res_pe.get("options") or {})
        and const.CONF_PRICE_ENTITY not in (res_pe.get("data") or {})
    )

    # 3b. D10-s1-03 check: full tibber setup wizard non-connection keys in entry.data
    hass_s103 = FakeHass()
    flow_s103 = cf.HeatPumpOptimizerConfigFlow()
    flow_s103.hass = hass_s103
    flow_s103.context = {"source": "user"}
    with patch.object(cf, "validate_tibber_token", AsyncMock(return_value="ok")):
        await flow_s103.async_step_user({"name": "HP", "price_source": "tibber", "weather_entity": "weather.home"})
        await flow_s103.async_step_price_tibber({"tibber_token": "tok-1"})
        await flow_s103.async_step_user_sensors({"indoor": {"indoor_temp_entity": "sensor.in"}})
        await flow_s103.async_step_temperature({
            "target_temperature": 21.0, "min_temperature": 18.0, "max_temperature": 24.0,
            "comfort_temp_day": 21.0, "comfort_temp_night": 19.0, "day_start_hour": 7, "day_end_hour": 22,
        })
        await flow_s103.async_step_thermal({
            "house_thermal_mass": 12.0, "house_heat_loss_coefficient": 0.16,
            "slab_thermal_mass": 10.0, "slab_heat_transfer": 0.8,
            "heat_pump_cop_nominal": 3.5, "heat_pump_max_power": 4.0, "heat_pump_min_power": 1.0,
            "buffer_tank_volume": 35.0, "optimization_interval": 30,
            "price_weight": 1.0, "comfort_weight": 5.0,
        })
        await flow_s103.async_step_zones({})
        await flow_s103.async_step_dhw({
            "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_setpoint": 55.0,
            "dhw_min_temperature": 45.0, "dhw_daily_consumption": 150.0, "dhw_cooling_rate": 0.3,
        })
        await flow_s103.async_step_weather_sensitivity({"wind_sensitivity_factor": 0.03, "rain_heat_loss_multiplier": 1.15})
        res_s103 = await flow_s103.async_step_setup_overview({})
    extra_data_keys = set((res_s103.get("data") or {}).keys()) - set(entry_config.DATA_ONLY)
    results["non_connection_settings_in_data"] = len(extra_data_keys)
    results["setup_options_keys_stored"] = len(res_s103.get("options") or {})

    # 3c. D10-s2-01 check: reconfigure updates options-saved indoor_temp_entity
    hass_s201 = FakeHass()
    e_s201 = FakeEntry(
        entry_id="s201",
        data={"name": "HP", "price_source": "tibber", "tibber_token": "tok-1", "weather_entity": "weather.home"},
        options={"indoor_temp_entity": "sensor.old_in"},
        unique_id=cf.entry_identity({"tibber_token": "tok-1", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.old_in"}),
    )
    hass_s201.config_entries.entries.append(e_s201)
    flow_s201 = cf.HeatPumpOptimizerConfigFlow()
    flow_s201.hass = hass_s201
    flow_s201.context = {"source": "reconfigure", "entry_id": "s201"}
    with patch.object(cf, "validate_tibber_token", AsyncMock(return_value="ok")):
        await flow_s201.async_step_reconfigure()
        await flow_s201.async_step_user({"name": "HP", "price_source": "tibber", "weather_entity": "weather.home"})
        await flow_s201.async_step_price_tibber({"tibber_token": "tok-1"})
        await flow_s201.async_step_user_sensors({"indoor_temp_entity": "sensor.new_in"})
    results["d10_s2_01_reconfigure_lost_edit"] = int(e_s201.options.get("indoor_temp_entity") != "sensor.new_in")

    # 4. reauthentication-flow: accepts different account token & rewrites unique_id
    hass_ra = FakeHass()
    uid_before = cf.entry_identity({"tibber_token": "tok-account-A", "weather_entity": "weather.home"})
    entry_ra = FakeEntry(
        entry_id="ra1",
        data={"name": "HP", "price_source": "tibber", "tibber_token": "tok-account-A", "weather_entity": "weather.home"},
        options={},
        unique_id=uid_before,
    )
    hass_ra.config_entries.entries.append(entry_ra)
    flow_ra = cf.HeatPumpOptimizerConfigFlow()
    flow_ra.hass = hass_ra
    flow_ra.context = {"source": "reauth", "entry_id": "ra1"}
    orig_id_update = cf.identity_update
    if perturb == "reauth-mismatch":
        def _refuse_mismatch(h: Any, e: Any, *, data: Any = None, options: Any = None) -> Any:
            res = orig_id_update(h, e, data=data, options=options)
            if "unique_id" in res:
                raise AbortFlow("wrong_account")
            return res
        ra_ctx = patch.object(cf, "identity_update", _refuse_mismatch)
    else:
        ra_ctx = patch.object(cf, "identity_update", orig_id_update)
    reauth_aborted_reason = ""
    try:
        with patch.object(cf, "validate_tibber_token", AsyncMock(return_value="ok")), ra_ctx:
            await flow_ra.async_step_reauth({"tibber_token": "tok-account-A"})
            res_ra = await flow_ra.async_step_reauth_confirm({"tibber_token": "tok-account-B"})
            reauth_aborted_reason = str(res_ra.get("reason", ""))
    except AbortFlow as ab:
        reauth_aborted_reason = str(ab.reason)
    results["reauth_accepts_other_account"] = int(
        reauth_aborted_reason == "reauth_successful" and entry_ra.unique_id != uid_before
    )

    # 4b. _entry_from_context fallback when entry_id missing on multi-entry install
    hass_ctx = FakeHass()
    hass_ctx.config_entries.entries.extend([
        FakeEntry(entry_id="eA", data={"name": "A", "price_source": "tibber", "tibber_token": "tok-A", "weather_entity": "weather.a"}, options={}),
        FakeEntry(entry_id="eB", data={"name": "B", "price_source": "tibber", "tibber_token": "tok-B", "weather_entity": "weather.b"}, options={}),
    ])
    flow_ctx = cf.HeatPumpOptimizerConfigFlow()
    flow_ctx.hass = hass_ctx
    flow_ctx.context = {"source": "reconfigure"}
    picked = flow_ctx._entry_from_context()
    results["reauth_context_fallback_wrong_entry"] = int(picked is not None and picked.entry_id == "eA")

    # 5. action-setup: services.py async_setup_services shape
    if perturb == "action-setup-shape":
        def _cb_setup(h: Any) -> None:
            services.async_register_services(h)
        _cb_setup._hass_callback = True  # type: ignore[attr-defined]
        with patch.object(services, "async_setup_services", _cb_setup, create=True), \
             patch.object(pkg, "_async_register_services", _cb_setup):
            v1 = int(not hasattr(services, "async_setup_services"))
            v2 = int(not getattr(services.async_setup_services, "_hass_callback", False))
            v3 = int(inspect.iscoroutinefunction(pkg._async_register_services))
    else:
        v1 = int(not hasattr(services, "async_setup_services"))
        v2 = int(not getattr(services.async_register_services, "_hass_callback", False))
        v3 = int(inspect.iscoroutinefunction(pkg._async_register_services))
    results["action_setup_shape_violations"] = v1 + v2 + v3

    # 6. dependency-transparency: manifest.json requirements exact-pin check
    manifest = json.loads((PKG / "manifest.json").read_text())
    reqs = list(manifest.get("requirements") or [])
    if perturb == "manifest-exact-pins":
        reqs = ["numpy==2.5.5", "scipy==1.18.1"]
    results["unpinned_manifest_requirements"] = sum(1 for r in reqs if "==" not in r)
    results["threadpoolctl_in_manifest"] = int(any("threadpoolctl" in r for r in reqs))

    # 7. entity-unique-id: redundant platform/domain inside unique_id
    hass_e = FakeHass()
    entry_e = FakeEntry(
        entry_id="ent1",
        data={"name": "HP", "price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"},
        options={"dhw_enabled": True, "hybrid_source_enabled": True},
    )
    orig_pin = HeatPumpOptimizerEntity._pin_identity
    if perturb == "unique-id-strip":
        def _stripped_pin(self: Any, entry: Any, key: str, translation_key: str | None = None, object_id: str | None = None) -> None:
            plat = self._platform_domain
            cleaned = key.replace(f"_{plat}", "").replace(plat, "main") if plat else key
            orig_pin(self, entry, cleaned, translation_key, object_id)
        pin_ctx = patch.object(HeatPumpOptimizerEntity, "_pin_identity", _stripped_pin)
    else:
        pin_ctx = patch.object(HeatPumpOptimizerEntity, "_pin_identity", orig_pin)
    with pin_ctx:
        entities = await _collect_entities(hass_e, entry_e)
    redundant = []
    missing_has_name = 0
    missing_uid = 0
    for pname, ent in entities:
        uid = getattr(ent, "unique_id", None) or getattr(ent, "_attr_unique_id", None) or ""
        if not uid:
            missing_uid += 1
        suffix = uid.removeprefix(f"{entry_e.entry_id}_")
        # Feature noun phrase sensor_gap_advisor starts with "sensor_" but names missing-sensor advice, not its platform.
        if suffix == pname or suffix.endswith(f"_{pname}") or const.DOMAIN in suffix:
            redundant.append((pname, uid))
        if not getattr(ent, "_attr_has_entity_name", False) and not getattr(ent, "has_entity_name", False):
            missing_has_name += 1
    results["entities_instantiated"] = len(entities)
    results["redundant_platform_in_unique_id"] = len(redundant)
    results["entities_missing_has_entity_name"] = missing_has_name
    results["entities_missing_unique_id"] = missing_uid

    # 8. action-exceptions: climate._async_publish_displace_from_current_action swallows Exception
    hass_c = FakeHass()
    entry_c = FakeEntry(
        entry_id="clim1",
        data={"name": "HP", "price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"},
        options={},
    )
    coord_c = HeatPumpOptimizerCoordinator(hass_c, entry_c)
    clim = climate.HeatPumpOptimizerClimate(coord_c, entry_c)
    warnings_seen: list[str] = []

    class _Cap(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            if record.levelno >= logging.WARNING:
                warnings_seen.append(record.getMessage())

    handler = _Cap()
    climate._LOGGER.addHandler(handler)
    swallowed = 0
    try:
        orig_pub = climate.HeatPumpOptimizerClimate._async_publish_displace_from_current_action
        if perturb == "climate-raise":
            async def _raising_pub(self: Any, reason: str) -> None:
                try:
                    await self.coordinator.async_publish_current_action(reason=reason)
                except Exception as err:
                    raise HomeAssistantError("mqtt failed") from err
            pub_ctx = patch.object(climate.HeatPumpOptimizerClimate, "_async_publish_displace_from_current_action", _raising_pub)
        else:
            pub_ctx = patch.object(climate.HeatPumpOptimizerClimate, "_async_publish_displace_from_current_action", orig_pub)
        with pub_ctx, patch.object(coord_c, "async_publish_current_action", AsyncMock(side_effect=RuntimeError("mqtt down"))):
            try:
                await clim._async_publish_displace_from_current_action("manual_hvac_mode")
                swallowed = int(len(warnings_seen) >= 1)
            except Exception:
                swallowed = 0
    finally:
        climate._LOGGER.removeHandler(handler)
    results["swallowed_climate_displace_exceptions"] = swallowed

    # 9. parallel-updates, brands, data_description, triggers/conditions, docs-actions
    results["platforms_missing_parallel_updates"] = sum(
        1 for _, mod in PLATFORMS if not isinstance(getattr(mod, "PARALLEL_UPDATES", None), int)
    )
    brand_dir = PKG / "brand"
    brand_pngs = 0
    if brand_dir.is_dir():
        for p in brand_dir.glob("*.png"):
            b = p.read_bytes()
            if b[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", b[16:24])
                if w > 0 and h > 0:
                    brand_pngs += 1
    results["brand_png_assets"] = brand_pngs

    strings = json.loads((PKG / "strings.json").read_text())
    missing_dd = 0
    def _walk_dd(obj: dict[str, Any]) -> None:
        nonlocal missing_dd
        data = obj.get("data") or {}
        desc = obj.get("data_description") or {}
        for k in data:
            if k not in desc or not str(desc[k]).strip():
                missing_dd += 1
        for sec in (obj.get("sections") or {}).values():
            if isinstance(sec, dict):
                _walk_dd(sec)
    for top in ("config", "options"):
        for sobj in (strings.get(top, {}).get("step") or {}).values():
            _walk_dd(sobj)
    results["strings_missing_data_description"] = missing_dd

    svcs_yaml = yaml.safe_load((PKG / "services.yaml").read_text())
    doc_blob = "\n".join(p.read_text() for p in [pathlib.Path("README.md"), *sorted(pathlib.Path("docs").glob("*.md"))])
    results["services_total"] = len(svcs_yaml)
    results["services_undocumented"] = sum(1 for s in svcs_yaml if s not in doc_blob)
    results["service_fields_undocumented"] = sum(
        1 for cfg in svcs_yaml.values() for f in ((cfg or {}).get("fields") or {}) if f not in doc_blob
    )
    results["trigger_or_condition_files"] = sum(
        1 for n in ("trigger.py", "condition.py", "device_trigger.py", "device_condition.py", "triggers.yaml", "conditions.yaml")
        if (PKG / n).exists()
    )

    # 10. Verify runtime-data ConfigEntry annotations on all 12 entry points
    entry_point_names = {
        "async_setup_entry", "async_unload_entry", "async_migrate_entry", "async_remove_entry",
        "async_remove_config_entry_device", "async_get_options_flow",
        "async_get_config_entry_diagnostics", "async_get_device_diagnostics",
    }
    bare_entries = 0
    typed_entries = 0
    for rel in ("__init__.py", "sensor.py", "binary_sensor.py", "button.py", "climate.py", "switch.py", "datetime.py", "diagnostics.py", "config_flow.py"):
        tree = ast.parse((PKG / rel).read_text(), rel)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in entry_point_names:
                for arg in node.args.args:
                    if arg.arg in ("entry", "config_entry"):
                        ann = ast.unparse(arg.annotation) if arg.annotation else ""
                        if ann == "HeatPumpOptimizerConfigEntry":
                            typed_entries += 1
                        else:
                            bare_entries += 1
    results["entry_points_typed_config_entry"] = typed_entries
    results["entry_points_bare_config_entry"] = bare_entries

    # 11. docs-installation-parameters & docs-configuration-parameters label/key presence
    cfg_doc = pathlib.Path("docs/configuration.md").read_text()
    setup_doc = pathlib.Path("docs/setup.md").read_text()
    all_cfg_docs = cfg_doc + "\n" + setup_doc + "\n" + pathlib.Path("README.md").read_text()
    def _label_gaps(top: str) -> int:
        gaps = 0
        for sobj in (strings.get(top, {}).get("step") or {}).values():
            for k, lbl in (sobj.get("data") or {}).items():
                if k not in all_cfg_docs and str(lbl) not in all_cfg_docs:
                    gaps += 1
            for sec in (sobj.get("sections") or {}).values():
                if isinstance(sec, dict):
                    for k, lbl in (sec.get("data") or {}).items():
                        if k not in all_cfg_docs and str(lbl) not in all_cfg_docs:
                            gaps += 1
        return gaps
    results["config_fields_missing_exact_label_or_key_in_docs"] = _label_gaps("config")
    results["options_fields_missing_exact_label_or_key_in_docs"] = _label_gaps("options")

    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=[
        "appropriate-polling",
        "config-flow-name",
        "price-entity-data",
        "reauth-mismatch",
        "action-setup-shape",
        "manifest-exact-pins",
        "unique-id-strip",
        "climate-raise",
    ], default=None)
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _read_swapins()
    results = asyncio.run(run_checks(args.perturb))
    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swap1 = _read_swapins()
    tf = (t_proc / t_thr) if t_thr > 0 else 1.0
    load1 = os.getloadavg()[0]
    swapins = (swap1 - swap0) if (swap0 >= 0 and swap1 >= 0) else -1

    for k, v in results.items():
        print(f"RESULT {k}={v} count")
    print(f"RESULT perturb={args.perturb or 'none'} flag")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
