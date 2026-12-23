"""Metric: entities (all six platforms) whose state/attributes show or follow the disinfection switch.

Run (from the export root):
    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/disinfection_switch_surface.py [--publish]
Instrumented production symbol: DisinfectionSwitch.view (payload key "dhw_disinfection_switch"),
    read by every platform's async_setup_entry.
Expected if the observe-mode claim ("shown on the hot water sensor's attributes") holds:
    count >= 1. Observed expectation: 0.
Perturbation: --publish wraps the hot water temperature sensor's extra_state_attributes,
    in memory, to carry the block; the count must go from 0 to 1.
"""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 1)[0]); import checkenv  # noqa: F401  thread pin and closing RESULT lines
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio, importlib, logging, sys
from datetime import datetime, timedelta, timezone
from unittest import mock

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

logging.disable(logging.CRITICAL)
PUBLISH = "--publish" in sys.argv
NOW = datetime(2026, 1, 12, 6, 0, tzinfo=timezone.utc)
PLATFORMS = ("sensor", "binary_sensor", "climate", "switch", "button", "datetime")
PROPS = ("native_value", "is_on", "current_temperature", "target_temperature", "hvac_mode",
         "hvac_action", "preset_mode", "available", "icon", "extra_state_attributes")
KEY = "dhw_disinfection_switch"
SWITCH = "switch.pump_disinfect"


class Bus:
    def __init__(self, base):
        self.base, self.fired = base, []
    def async_fire(self, *a, **k):
        self.fired.append((a, k))
    def __getattr__(self, n):
        return getattr(self.base, n)


def solve(state):
    """A real coordinator cycle in observe mode with the pump's switch reading ``state``."""
    hass = FakeHass()
    hass.bus = Bus(hass.bus)
    for ent, val, unit in (("sensor.indoor", 21.0, "°C"), ("sensor.outdoor", -3.0, "°C"),
                           ("sensor.dhw", 50.0, "°C"), (SWITCH, state, None)):
        hass.states.set(ent, FakeState(str(val), unit=unit))
    entry = FakeEntry(data={
        "tibber_token": "x", "weather_entity": "weather.home", "dhw_tank_volume": 200.0,
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "dhw_temp_entity": "sensor.dhw", "dhw_disinfection_switch_entity": SWITCH,
        "dhw_disinfection_mode": "observe"})
    c = HeatPumpOptimizerCoordinator(hass, entry)
    hour = NOW.replace(minute=0)
    c._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                  "starts_at": (hour + timedelta(hours=h - 26)).isoformat()} for h in range(74)]
    c._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": -3.0,
                            "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]
    async def none():
        return None
    c._fetch_tibber_prices = c._fetch_weather_forecast = c._fetch_solar_forecast = none
    c.data = asyncio.run(c._async_update_data())
    return c, entry


def entities(c, entry):
    out = []
    entry.runtime_data = c
    for name in PLATFORMS:
        mod = importlib.import_module(f"heatpump_optimizer.{name}")
        def add(new, *a, **k):
            for e in new:
                e.hass = c.hass
                out.append((name, e))
        asyncio.run(mod.async_setup_entry(c.hass, entry, add))
    if PUBLISH:
        ent = next(e for _, e in out if type(e).__name__ == "DHWTemperatureSensor")
        cls = ent.__class__
        orig = cls.extra_state_attributes
        def wrapped(self):
            attrs = dict(orig.__get__(self) or {})
            if KEY in (self.coordinator.data or {}):
                attrs[KEY] = self.coordinator.data[KEY]
            return attrs
        ent.__class__ = type(cls.__name__ + "P", (cls,), {"extra_state_attributes": property(wrapped)})
    return out


errors = set()


def snapshot(ents):
    snap = {}
    for i, (plat, e) in enumerate(ents):
        row = {}
        for p in PROPS:
            try:
                row[p] = repr(getattr(e, p))
            except AttributeError:
                continue
            except Exception as err:  # reported below, never silent
                errors.add(f"{plat}.{type(e).__name__}.{p}: {err!r}")
        snap[f"{plat}.{getattr(e, 'unique_id', None) or getattr(e, '_attr_unique_id', None) or i}"] = row
    return snap


def differ(a, b):
    return sorted(k for k in a if a[k] != b.get(k))


with mock.patch.object(dt_util, "now", lambda *a, **k: NOW), \
        mock.patch.object(dt_util, "utcnow", lambda *a, **k: NOW):
    runs = {}
    for label, state in (("off", "off"), ("off2", "off"), ("on", "on"), ("lost", "unavailable")):
        c, entry = solve(state)
        es = entities(c, entry)
        runs[label] = (c, entry, es, snapshot(es))
    off, on = runs["off"], runs["on"]
    print(f"RESULT entities_set_up={len(off[2])} count")
    print(f"RESULT payload_block_off={off[0].data.get(KEY)} dict")
    print(f"RESULT payload_block_on={on[0].data.get(KEY)} dict")
    pkeys = sorted(k for k in off[0].data if off[0].data[k] != on[0].data.get(k))
    print(f"RESULT null_control_payload_keys_changed={len(pkeys)} keys {pkeys}")
    noise = differ(off[3], runs["off2"][3])
    print(f"RESULT same_input_noise={len(noise)} entities {noise}")
    flip = [k for k in differ(off[3], on[3]) if k not in noise]
    print(f"RESULT entities_changing_on_flip={len(flip)} entities {flip}")
    shows = sorted({k for r in (off, on) for k, row in r[3].items()
                    if KEY + "'" in str(row) or "turned_on_by_optimizer" in str(row)})
    print(f"RESULT entities_containing_switch_block={len(shows)} entities {shows}")
    name = sorted(k for k, row in on[3].items() if SWITCH in str(row))
    print(f"RESULT partial_entities_naming_switch_id_healthy={len(name)} entities {name}")
    lost = sorted(k for k, row in runs["lost"][3].items()
                  if SWITCH in str(row) or "disinfection_switch" in str(row))
    print(f"RESULT partial_entities_naming_switch_when_unavailable={len(lost)} entities {lost}")
    print(f"RESULT issues_on={len(getattr(on[0].hass, 'issues', []))} count")
    diag = importlib.import_module("heatpump_optimizer.diagnostics")
    on[1].runtime_data = on[0]
    try:
        dump = asyncio.run(diag.async_get_config_entry_diagnostics(on[0].hass, on[1]))
        print(f"RESULT partial_diagnostics_download_has_block={int('turned_on_by_optimizer' in str(dump))} bool")
    except Exception as err:
        print(f"RESULT partial_diagnostics_download_has_block=error {err!r}")

card = open("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", encoding="utf-8").read()
print(f"RESULT card_reads_switch_block={card.count('turned_on_by_optimizer')} occurrences")
for e in sorted(errors):
    print("  property error:", e)
