"""D12.M1 levels ha_version_floor / ha_version_typed: the integration set up on a REAL Home Assistant of that version.

Metric (one line): real_core_failures = steps (setup, plan, states, reload, unload) that fail on the installed core, over two plants.
Run from the repository root with a venv of that core (uv venv -p 3.13 V; uv pip install homeassistant==V numpy scipy):
  <venv>/bin/python dev/audit/rounds/round13/D12/s1/realcore_setup.py
Hooks: heatpump_optimizer:async_setup_entry through hass.config_entries.async_setup. No test stub is imported.
Perturbation: HPO_BREAK=1 maps no price entity: real_core_failures must rise from 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected 0 on 2025.6.0 and 2026.12.4. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, inspect, logging, sys, tempfile  # noqa: E401,E402
from datetime import timedelta  # noqa: E402
from pathlib import Path  # noqa: E402
from types import MappingProxyType  # noqa: E402

from homeassistant import bootstrap, loader  # noqa: E402
from homeassistant.auth import auth_manager_from_config  # noqa: E402
from homeassistant.config_entries import ConfigEntries, ConfigEntry, ConfigEntryState  # noqa: E402
from homeassistant.const import __version__  # noqa: E402
from homeassistant.core import CoreState, HomeAssistant, SupportsResponse  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

BASE = {"price_source": "entity", "price_entity": "sensor.price", "weather_entity": "weather.home", "target_temperature": 21.0,
        "min_temperature": 17.0, "max_temperature": 23.0}
PLANTS = {
    "minimal": BASE,
    "rich": {**BASE, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "dhw_enabled": True, "dhw_tank_volume": 200.0,
             "dhw_temp_entity": "sensor.tank", "pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.3, "heat_pump_power_entity": "sensor.power",
             "two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07},
}


def entry_of(cfg):
    have = dict(version=1, minor_version=1, domain="heatpump_optimizer", title="HPO", data=cfg, options={}, source="user", unique_id=None,
                entry_id="realcore", discovery_keys=MappingProxyType({}), subentries_data=None)
    return ConfigEntry(**{k: v for k, v in have.items() if k in inspect.signature(ConfigEntry.__init__).parameters})


async def plant_run(plant, conf):
    hass = HomeAssistant(conf)
    failed, log = [], []

    class Tap(logging.Handler):
        def emit(self, r):
            if r.levelno >= logging.ERROR:
                log.append(f"{r.name}: {r.getMessage()[:200]}")
    tap = Tap()
    logging.getLogger().addHandler(tap)
    await hass.config.async_set_time_zone("Europe/Stockholm") if hasattr(hass.config, "async_set_time_zone") else None
    hass.config.latitude, hass.config.longitude, hass.config.currency = 59.33, 18.07, "SEK"
    loader.async_setup(hass)
    hass.config_entries = ConfigEntries(hass, {})
    await bootstrap.async_load_base_functionality(hass)
    hass.auth = await auth_manager_from_config(hass, [{"type": "homeassistant"}], [])
    hass.set_state(CoreState.running)
    day = dt_util.start_of_local_day()

    def rows(d):
        return [{"start": (day + timedelta(days=d, hours=h)).isoformat(), "end": (day + timedelta(days=d, hours=h + 1)).isoformat(), "value": 0.6 + 0.05 * (h % 12)} for h in range(24)]
    hass.states.async_set("sensor.price", "0.8", {"unit_of_measurement": "SEK/kWh", "raw_today": rows(0), "raw_tomorrow": rows(1)})
    hass.states.async_set("weather.home", "cloudy", {"temperature": -3.0, "temperature_unit": "°C", "wind_speed_unit": "m/s", "precipitation_unit": "mm"})
    for eid, v, u, c in (("indoor", "21.0", "°C", "temperature"), ("outdoor", "-3.0", "°C", "temperature"), ("tank", "50", "°C", "temperature"), ("power", "1500", "W", "power")):
        hass.states.async_set(f"sensor.{eid}", v, {"unit_of_measurement": u, "device_class": c, "state_class": "measurement"})

    async def forecasts(call):
        now = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
        return {"weather.home": {"forecast": [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -3.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80} for h in range(48)]}}
    hass.services.async_register("weather", "get_forecasts", forecasts, supports_response=SupportsResponse.ONLY)
    cfg = dict(PLANTS[plant])
    if os.environ.get("HPO_BREAK"):
        cfg.pop("price_entity")
    entry = entry_of(cfg)
    mine = []
    try:
        await hass.config_entries.async_add(entry)
        await asyncio.wait_for(hass.async_block_till_done(), 60)
        if entry.state is not ConfigEntryState.LOADED:
            failed.append(f"setup:{entry.state}")
        else:
            coord = entry.runtime_data
            for _ in range(240):
                if (coord.data or {}).get("optimization_status") not in (None, "not_run"):
                    break
                await asyncio.sleep(0.25)
            if not (coord.data.get("horizon") or {}).get("space_power"):
                failed.append(f"plan:{coord.data.get('optimization_status')}")
            mine = [s for s in hass.states.async_all() if s.entity_id not in ("sensor.price", "weather.home", "sensor.indoor", "sensor.outdoor", "sensor.tank", "sensor.power")]
            if len(mine) < 40:
                failed.append(f"states:{len(mine)}")
            if not await hass.config_entries.async_reload(entry.entry_id) or entry.state is not ConfigEntryState.LOADED:
                failed.append("reload")
            if not await hass.config_entries.async_unload(entry.entry_id):
                failed.append("unload")
    except Exception as e:  # noqa: BLE001
        failed.append(f"raise:{type(e).__name__}:{e}")
    await hass.async_stop(force=True)
    logging.getLogger().removeHandler(tap)
    print(f"core={__version__} plant={plant} states={len(mine)} unavailable={sum(s.state == 'unavailable' for s in mine)} failed={failed} errors={sorted(set(log))[:6]}", flush=True)
    return len(failed)


def main():
    n = 0
    for plant in PLANTS:
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "custom_components").symlink_to(Path("custom_components").resolve())
            n += asyncio.run(plant_run(plant, d))
            for m in [m for m in sys.modules if m.split(".")[0] == "custom_components"]:
                del sys.modules[m]
            sys.path[:] = [p for p in sys.path if p != d]
    print(f"RESULT ha_version={__version__}\nRESULT real_core_failures={n} count")


if __name__ == "__main__":
    main()
