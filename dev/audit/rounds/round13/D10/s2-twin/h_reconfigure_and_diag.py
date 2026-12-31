"""D10-s2 non-findings & exemptions harness: Q1 register, discovery/device exemptions, reconfiguration-flow (incl. D10-s2-01), and diagnostics structure.

Metric: counts Q1 register failures, discovery/device exemption contradictions, D10-s2-01 reproduction, and diagnostics structural keys.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_reconfigure_and_diag.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  q1_failures=0 count (exact)
  discovery_manifest_keys=0 count (exact)
  discovery_flow_steps=0 count (exact)
  device_create_or_remove_sites=0 count (exact)
  d10_s2_01_reproduces=0 bool (exact)
  diag_has_config_entry_fn=1 bool (exact)
  diag_top_level_keys=13 count (exact)
Machine: linux x86_64 shared cloud container (counts are contention-immune).
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import asyncio
import json
import pathlib
import resource
import sys
import time
from unittest.mock import AsyncMock, patch

import yaml

ROOT = pathlib.Path("custom_components/heatpump_optimizer")
sys.path.insert(0, os.getcwd())
sys.path.insert(0, "tests")

from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.const import CONF_NAME  # noqa: E402

from custom_components.heatpump_optimizer import (  # noqa: E402
    config_flow,
    const,
    coordinator as coord_mod,
    diagnostics,
)


async def _check_d10_s2_01() -> int:
    hass = FakeHass()
    hass.states.set("weather.home", type("S", (), {"state": "sunny", "attributes": {"forecast": []}})())
    hass.states.set("sensor.in1", type("S", (), {"state": "21.0", "attributes": {"unit_of_measurement": "°C"}})())
    hass.states.set("sensor.in2", type("S", (), {"state": "22.0", "attributes": {"unit_of_measurement": "°C"}})())
    entry = FakeEntry(
        data={
            CONF_NAME: "Home",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
            const.CONF_TIBBER_TOKEN: "tok-synthetic",
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.in1",
        },
        options={},
        entry_id="rec_check",
    )
    entry.title = "Home"
    entry.unique_id = config_flow.entry_identity(entry.data)
    entry.runtime_data = coord_mod.HeatPumpOptimizerCoordinator(hass, entry)

    def _apply_update(e, **kw):
        for k in ("data", "options", "title", "unique_id"):
            if k in kw:
                setattr(e, k, kw[k])

    opt_flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    opt_flow.hass = hass
    with (
        patch.object(hass.config_entries, "async_update_entry", side_effect=_apply_update),
        patch.object(hass.config_entries, "async_reload", new=AsyncMock(return_value=True)),
        patch.object(config_flow, "tibber_token_error", new=AsyncMock(return_value=None)),
    ):
        await opt_flow.async_step_entities({const.CONF_INDOOR_TEMP_ENTITY: "sensor.in1"})
        rec = config_flow.HeatPumpOptimizerConfigFlow()
        rec.hass = hass
        rec.context = {"source": "reconfigure", "entry_id": entry.entry_id}
        with patch.object(rec, "_entry_from_context", return_value=entry):
            await rec.async_step_reconfigure()
            await rec.async_step_user({
                CONF_NAME: "Home",
                const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
                const.CONF_WEATHER_ENTITY: "weather.home",
            })
            await rec.async_step_price_tibber({const.CONF_TIBBER_TOKEN: "tok-synthetic"})
            await rec.async_step_user_sensors({const.CONF_INDOOR_TEMP_ENTITY: "sensor.in2"})
    in_force = {**entry.data, **entry.options}
    return 0 if in_force.get(const.CONF_INDOOR_TEMP_ENTITY) == "sensor.in2" else 1


async def _check_diag_structure() -> tuple[int, int]:
    hass = FakeHass()
    entry = FakeEntry(
        data={
            CONF_NAME: "Synthetic Home",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
            const.CONF_TIBBER_TOKEN: "tok-synthetic-000",
            const.CONF_WEATHER_ENTITY: "weather.home",
        },
        options={
            const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_OPEN_METEO,
            const.CONF_SOLAR_LOCATION: {"latitude": 59.0, "longitude": 18.0, "radius": 100},
        },
        entry_id="diag_check",
    )
    entry.title = "Synthetic Home"
    entry.runtime_data = coord_mod.HeatPumpOptimizerCoordinator(hass, entry)
    has_fn = 1 if callable(getattr(diagnostics, "async_get_config_entry_diagnostics", None)) else 0
    out = await diagnostics.async_get_config_entry_diagnostics(hass, entry)
    return has_fn, len(out)


def main() -> int:
    qs_rules = yaml.safe_load((ROOT / "quality_scale.yaml").read_text())["rules"]
    q1_fail = sum(
        1 for v in qs_rules.values()
        if (v if isinstance(v, str) else v["status"]) not in ("done", "exempt")
        or (not isinstance(v, str) and v["status"] == "exempt" and not str(v.get("comment", "")).strip())
        or v == "exempt"
    )
    manifest = json.loads((ROOT / "manifest.json").read_text())
    disc_keys = sum(
        1 for k in ("bluetooth", "dhcp", "homekit", "lorawan", "mqtt", "ssdp", "usb", "zeroconf")
        if k in manifest
    )
    cf_src = (ROOT / "config_flow.py").read_text()
    disc_steps = sum(
        1 for pat in (
            "def async_step_zeroconf", "def async_step_dhcp", "def async_step_ssdp",
            "def async_step_bluetooth", "def async_step_usb", "def async_step_mqtt",
            "def async_step_homekit", "def async_step_hassio",
        )
        if pat in cf_src
    )
    dev_sites = sum(
        p.read_text().count("async_remove_config_entry_device")
        + p.read_text().count("async_remove_device")
        + p.read_text().count("async_get_or_create")
        for p in sorted(ROOT.glob("*.py"))
    )
    d10_s2_01 = asyncio.run(_check_d10_s2_01())
    diag_fn, diag_keys = asyncio.run(_check_diag_structure())

    print(f"RESULT q1_failures={q1_fail} count")
    print(f"RESULT discovery_manifest_keys={disc_keys} count")
    print(f"RESULT discovery_flow_steps={disc_steps} count")
    print(f"RESULT device_create_or_remove_sites={dev_sites} count")
    print(f"RESULT d10_s2_01_reproduces={d10_s2_01} bool")
    print(f"RESULT diag_has_config_entry_fn={diag_fn} bool")
    print(f"RESULT diag_top_level_keys={diag_keys} count")
    t_cpu = time.thread_time()
    p_cpu = time.process_time()
    tf = (p_cpu / t_cpu) if t_cpu > 0 else 1.0
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
