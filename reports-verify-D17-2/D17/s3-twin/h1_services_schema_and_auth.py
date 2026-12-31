#!/usr/bin/env python3
# Metric: count of service registration/schema/doc/auth mismatches across all 18 services (exact).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h1_services_schema_and_auth.py
# Expected: mismatches >= 0 (baseline check; perturbation mutates SERVICE_SCHEMA_SET_THERMAL_PARAMS / admin check and moves count).
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 (4 vCPU container)
from __future__ import annotations

import asyncio
import json
import os
import sys
import time
from pathlib import Path
from unittest import mock

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests"))

import yaml
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import ServiceCall, SupportsResponse
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from homeassistant.helpers import service as ha_service

from harness import FakeEntry, FakeHass
from heatpump_optimizer import const, services
from heatpump_optimizer.schema_lib import vol

PKG = ROOT / "custom_components" / "heatpump_optimizer"

# Doc oracle from docs/configuration.md:1961-1995 (and services.yaml:7-12).
DOC_ADMIN = {
    "set_thermal_parameters", "apply_schedule", "apply_topology", "assign_entity",
    "factory_reset", "debug_collect", "reset_heat_loss_learners",
    "restore_learned_snapshot", "export_tuning_brief", "suggest_settings",
}
DOC_RESPONSE = {
    "run_optimization": SupportsResponse.NONE,
    "set_away": SupportsResponse.NONE,
    "set_mode": SupportsResponse.NONE,
    "set_thermal_parameters": SupportsResponse.NONE,
    "simulate_plan": SupportsResponse.ONLY,
    "apply_schedule": SupportsResponse.OPTIONAL,
    "assign_entity": SupportsResponse.OPTIONAL,
    "apply_topology": SupportsResponse.OPTIONAL,
    "apply_manual_plan": SupportsResponse.OPTIONAL,
    "clear_manual_plan": SupportsResponse.OPTIONAL,
    "restore_learned_snapshot": SupportsResponse.OPTIONAL,
    "reset_heat_loss_learners": SupportsResponse.OPTIONAL,
    "factory_reset": SupportsResponse.OPTIONAL,
    "diagnose_interval": SupportsResponse.OPTIONAL,
    "debug_collect": SupportsResponse.OPTIONAL,
    "set_boost": SupportsResponse.NONE,
    "export_tuning_brief": SupportsResponse.ONLY,
    "suggest_settings": SupportsResponse.ONLY,
}
DOC_ACCEPTS_ENTRY_ID = {
    "set_thermal_parameters", "apply_schedule", "apply_topology", "assign_entity",
    "factory_reset", "debug_collect", "reset_heat_loss_learners",
    "restore_learned_snapshot", "export_tuning_brief", "suggest_settings",
    "apply_manual_plan", "clear_manual_plan", "diagnose_interval", "set_boost",
}
# Minimal valid payloads for zero-entry / missing-entry invocation.
MIN_DATA = {
    "run_optimization": {},
    "set_away": {"active": True},
    "set_mode": {"mode": "auto"},
    "set_thermal_parameters": {},
    "simulate_plan": {},
    "apply_schedule": {},
    "assign_entity": {"key": "buffer_tank_temp_entity", "entity_id": ""},
    "apply_topology": {"layout": "single_tank_valve"},
    "apply_manual_plan": {},
    "clear_manual_plan": {},
    "restore_learned_snapshot": {},
    "reset_heat_loss_learners": {},
    "factory_reset": {"entry_id": "missing_id", "scope": "settings"},
    "diagnose_interval": {},
    "debug_collect": {"action": "status"},
    "set_boost": {"channel": "space"},
    "export_tuning_brief": {},
    "suggest_settings": {"answer": "{}"},
}


def _extract_schema_fields(schema) -> dict[str, dict]:
    """Walk voluptuous Schema (including vol.All wrapping Schema) and extract field metadata."""
    inner = schema
    while hasattr(inner, "validators"):
        found = next((v for v in inner.validators if hasattr(v, "schema") and isinstance(v.schema, dict)), None)
        if found is None:
            break
        inner = found
    fields = {}
    if not hasattr(inner, "schema") or not isinstance(inner.schema, dict):
        return fields
    for k, v in inner.schema.items():
        name = getattr(k, "schema", k)
        required = isinstance(k, vol.Required)
        info = {"required": required, "min": None, "max": None, "options": None, "validator": repr(v)}
        validators = v.validators if hasattr(v, "validators") else (v,)
        for sub in validators:
            if isinstance(sub, vol.Range):
                info["min"] = sub.min
                info["max"] = sub.max
            elif isinstance(sub, vol.In):
                info["options"] = list(sub.container)
            elif hasattr(sub, "validators"):
                for s2 in sub.validators:
                    if isinstance(s2, vol.Range):
                        info["min"] = s2.min
                        info["max"] = s2.max
                    elif isinstance(s2, vol.In):
                        info["options"] = list(s2.container)
        fields[str(name)] = info
    return fields


class _RecordingServices:
    def __init__(self):
        self.handlers = {}
        self.schemas = {}
        self.supports_response = {}

    def async_register(self, domain, name, handler, schema=None, supports_response=SupportsResponse.NONE):
        assert domain == const.DOMAIN
        self.handlers[name] = handler
        self.schemas[name] = schema
        self.supports_response[name] = supports_response


def _audit(mutate_buffer_max=False):
    mismatches = []
    notes = []

    raw_yaml = yaml.safe_load((PKG / "services.yaml").read_text(encoding="utf-8"))
    strings_svc = json.loads((PKG / "strings.json").read_text(encoding="utf-8"))["services"]
    hass = FakeHass()
    rec = _RecordingServices()
    hass.services = rec

    admin_names = set()
    orig_admin = ha_service.async_register_admin_service

    def spy_admin(h, domain, name, handler, schema=None, supports_response=SupportsResponse.NONE):
        admin_names.add(name)
        return orig_admin(h, domain, name, handler, schema=schema, supports_response=supports_response)

    with mock.patch.object(services, "async_register_admin_service", side_effect=spy_admin):
        services.async_register_services(hass)

    yaml_set = set(raw_yaml)
    str_set = set(strings_svc)
    reg_set = set(rec.handlers)
    if not (yaml_set == str_set == reg_set == set(DOC_RESPONSE)):
        mismatches.append(f"service_sets: yaml={len(yaml_set)} str={len(str_set)} reg={len(reg_set)} diff={yaml_set ^ reg_set | yaml_set ^ str_set}")

    if admin_names != DOC_ADMIN:
        mismatches.append(f"admin_set: got={sorted(admin_names)} doc={sorted(DOC_ADMIN)}")

    # Compare supports_response and fields
    for name in sorted(reg_set):
        got_resp = rec.supports_response[name]
        exp_resp = DOC_RESPONSE.get(name)
        if got_resp != exp_resp:
            mismatches.append(f"{name}: supports_response got={got_resp} doc={exp_resp}")

        schema = rec.schemas[name]
        if mutate_buffer_max and name == "set_thermal_parameters":
            # Perturbation: simulate tightening buffer_cooling_rate max to 30.0
            sfields = _extract_schema_fields(schema)
            sfields["buffer_cooling_rate"]["max"] = 30.0
        else:
            sfields = _extract_schema_fields(schema)
        yfields = (raw_yaml[name] or {}).get("fields") or {}
        stfields = (strings_svc[name] or {}).get("fields") or {}

        if set(sfields) != set(yfields):
            mismatches.append(f"{name}: schema_vs_yaml_fields diff={sorted(set(sfields) ^ set(yfields))}")
        if set(yfields) != set(stfields):
            mismatches.append(f"{name}: yaml_vs_strings_fields diff={sorted(set(yfields) ^ set(stfields))}")

        for fname in sorted(set(sfields) & set(yfields)):
            sf = sfields[fname]
            yf = yfields[fname] or {}
            yreq = bool(yf.get("required", False))
            if sf["required"] != yreq:
                mismatches.append(f"{name}.{fname}: required schema={sf['required']} yaml={yreq}")
            sel = yf.get("selector") or {}
            if "number" in sel:
                nsel = sel["number"] or {}
                ymin, ymax = nsel.get("min"), nsel.get("max")
                if ymin is not None and sf["min"] is not None and float(ymin) != float(sf["min"]):
                    mismatches.append(f"{name}.{fname}: min yaml={ymin} schema={sf['min']}")
                if ymax is not None and sf["max"] is not None and float(ymax) != float(sf["max"]):
                    mismatches.append(f"{name}.{fname}: max yaml={ymax} schema={sf['max']}")
                if (ymin is not None and sf["min"] is None) or (ymax is not None and sf["max"] is None):
                    notes.append(f"{name}.{fname}: yaml range=({ymin},{ymax}) schema_range=({sf['min']},{sf['max']})")
            if "select" in sel:
                yopts = set(str(x) for x in (sel["select"].get("options") or []))
                if sf["options"] is not None:
                    sopts = set(str(x) for x in sf["options"])
                    if yopts != sopts:
                        mismatches.append(f"{name}.{fname}: options yaml={sorted(yopts)} schema={sorted(sopts)}")

    # Check zero-entry, missing entry_id, unloaded entry_id, and admin enforcement
    class _CtxUser:
        def __init__(self, is_admin):
            self.is_admin = is_admin

    class _Context:
        def __init__(self, user_id, is_admin=False):
            self.user_id = user_id
            self._user = _CtxUser(is_admin)

    class _Auth:
        async def async_get_user(self, uid):
            return _CtxUser(is_admin=(uid == "admin"))

    hass.auth = _Auth()
    unloaded = FakeEntry(data={}, entry_id="unloaded_1")
    unloaded.state = ConfigEntryState.NOT_LOADED
    hass.config_entries.entries.append(unloaded)

    def _call(name, data, user_id=None):
        from types import SimpleNamespace
        validated = rec.schemas[name](data) if rec.schemas[name] is not None else data
        ctx = _Context(user_id) if user_id is not None else _Context(None)
        call = SimpleNamespace(domain=const.DOMAIN, service=name, data=validated, context=ctx)
        return asyncio.run(rec.handlers[name](call))

    # Non-admin check for admin services
    for name in sorted(DOC_ADMIN):
        try:
            _call(name, dict(MIN_DATA[name]), user_id="user")
            mismatches.append(f"{name}: non-admin call was NOT refused with Unauthorized")
        except Unauthorized:
            pass
        except Exception as err:
            mismatches.append(f"{name}: non-admin raised {type(err).__name__}: {err}")

    # Zero loaded entries check (only unloaded_1 exists)
    for name in sorted(reg_set):
        try:
            _call(name, dict(MIN_DATA[name]), user_id=None)
            mismatches.append(f"{name}: zero-loaded-entry call succeeded instead of raising ServiceValidationError")
        except ServiceValidationError as err:
            exp_key = "config_entry_not_found" if name == "factory_reset" else "no_loaded_config_entry"
            if err.translation_key != exp_key:
                mismatches.append(f"{name}: zero-entry wrong translation_key={err.translation_key} exp={exp_key}")
        except Exception as err:
            mismatches.append(f"{name}: zero-entry raised {type(err).__name__}: {err}")

    # Missing / unloaded entry_id check for services accepting entry_id
    for name in sorted(DOC_ACCEPTS_ENTRY_ID):
        for bad_id, exp_key in (("no_such_entry", "config_entry_not_found"), ("unloaded_1", "config_entry_not_loaded")):
            payload = {**MIN_DATA[name], "entry_id": bad_id}
            try:
                _call(name, payload, user_id=None)
                mismatches.append(f"{name}: entry_id={bad_id} succeeded instead of raising")
            except ServiceValidationError as err:
                if err.translation_key != exp_key:
                    mismatches.append(f"{name}: entry_id={bad_id} wrong translation_key={err.translation_key} exp={exp_key}")
            except Exception as err:
                mismatches.append(f"{name}: entry_id={bad_id} raised {type(err).__name__}: {err}")

    return mismatches, notes, len(reg_set)


def main():
    t0 = time.thread_time()
    p0 = time.process_time()
    mismatches, notes, n_services = _audit(mutate_buffer_max=False)
    pm, _, _ = _audit(mutate_buffer_max=True)
    dt = max(time.thread_time() - t0, 1e-9)
    dp = time.process_time() - p0
    load1 = os.getloadavg()[0]
    swapins = 0
    if Path("/proc/vmstat").exists():
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])

    for m in mismatches:
        print(f"MISMATCH: {m}")
    for n in notes:
        print(f"NOTE: {n}")
    print(f"RESULT services_examined={n_services} count")
    print(f"RESULT mismatches={len(mismatches)} count")
    print(f"RESULT perturbed_mismatches={len(pm)} count")
    print(f"RESULT notes={len(notes)} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
