"""Metric: entities (all six platforms) whose state/attributes differ with power_cap_breach_c.

Run (from the export root):
    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/fuse_breach_surface.py [--publish]
Instrumented production symbol: HeatPumpOptimizer._publish_breach_reports
    (predictive_info["power_cap_breach_c"]), read by every platform's async_setup_entry.
Expected if the German fuse_guard_enabled claim holds: count >= 1. Observed expectation: 0.
Perturbation: --publish wraps one sensor's extra_state_attributes, in memory, to
    carry the key; the count must go from 0 to 1.
"""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 1)[0]); import checkenv  # noqa: F401  thread pin and closing RESULT lines
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio, copy, importlib, logging, re, sys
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
KEY = "power_cap_breach_c"


class Bus:
    def __init__(self, base):
        self.base, self.fired = base, []
    def async_fire(self, *a, **k):
        self.fired.append((a, k))
    def __getattr__(self, n):
        return getattr(self.base, n)


def solve(guard, house=10.9):
    """A real coordinator cycle: 16 A x 3 fuse (11.04 kW), house draws ``house`` kW, -15 C outside."""
    hass = FakeHass()
    hass.bus = Bus(hass.bus)
    for ent, val, unit in (("sensor.indoor", 21.0, "°C"), ("sensor.outdoor", -15.0, "°C"),
                           ("sensor.house", house, "kW"), ("sensor.power", 0.0, "kW")):
        hass.states.set(ent, FakeState(str(val), unit=unit))
    entry = FakeEntry(data={
        "tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "house_power_entity": "sensor.house", "heat_pump_power_entity": "sensor.power",
        "main_fuse_amperes": 16, "main_fuse_phases": 3, "fuse_guard_enabled": guard})
    c = HeatPumpOptimizerCoordinator(hass, entry)
    hour = NOW.replace(minute=0)
    c._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                  "starts_at": (hour + timedelta(hours=h - 26)).isoformat()} for h in range(74)]
    c._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": -15.0,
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
        ent = next(e for n, e in out if n == "sensor" and e.__class__.__name__ == "OptimizationStatusSensor") \
            if any(e.__class__.__name__ == "OptimizationStatusSensor" for _, e in out) else out[0][1]
        cls = ent.__class__
        orig = cls.extra_state_attributes
        def wrapped(self):
            attrs = dict(orig.__get__(self) or {})
            info = (self.coordinator.data or {}).get("predictive_info", {})
            if KEY in info:
                attrs[KEY] = info[KEY]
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
    guard, gentry = solve(True)
    nog, nentry = solve(False)

    # --- injected surface half: same payload, only the key changes
    ents = entities(guard, gentry)
    base = guard.data
    def with_breach(v):
        d = copy.copy(base)
        info = dict(d.get("predictive_info") or {})
        info.pop(KEY, None)
        if v is not None:
            info[KEY] = v
        d["predictive_info"] = info
        guard.data = d
        return snapshot(ents)
    zero, two, absent, zero2 = with_breach(0.0), with_breach(2.0), with_breach(None), with_breach(0.0)
    guard.data = base
    changed = sorted(set(differ(zero, two)) | set(differ(zero, absent)))
    print(f"RESULT entities_set_up={len(ents)} count")
    print(f"RESULT same_payload_noise={len(differ(zero, zero2))} entities")
    print(f"RESULT entities_differing_0_vs_2={len(differ(zero, two))} entities {differ(zero, two)}")
    print(f"RESULT entities_differing_0_vs_absent={len(differ(zero, absent))} entities {differ(zero, absent)}")
    print(f"RESULT entities_differing_total={len(changed)} entities")

    # --- real end-to-end half
    info = base.get("predictive_info") or {}
    ninfo = nog.data.get("predictive_info") or {}
    print(f"RESULT e2e_breach_guard_on={info.get(KEY)} degC")
    print(f"RESULT e2e_breach_guard_off={ninfo.get(KEY, 'absent')} degC")
    r = guard._optimization_result
    nr = nog._optimization_result
    floor = guard.effective_config.min_temperature
    two_zone = guard._thermal_params.two_zone_enabled
    print(f"RESULT e2e_floor={floor} degC")
    print(f"RESULT e2e_min_planned_room_guard_on={min(r.sensor_trajectory(two_zone)):.2f} degC")
    print(f"RESULT e2e_min_planned_room_guard_off={min(nr.sensor_trajectory(two_zone)):.2f} degC")

    snap = snapshot(ents)
    named = re.compile(r"power_cap_breach|comfort_shortfall|unreachable|(comfort|floor)[^'\"]{0,40}(breach|shortfall|unreach)"
                       r"(?!.*mold)", re.I)
    def hits(rx, items):
        return sorted(k for k, v in items if rx.search(str(v)) and "mold_floor" not in k)
    names = hits(named, ((k, v) for k, v in snap.items()))
    notices = list(getattr(guard.hass, "issues", []))
    calls = list(guard.hass.services.calls)
    fired = list(guard.hass.bus.fired)
    print(f"RESULT e2e_entities_naming_breach={len(names)} entities {names}")
    print(f"RESULT e2e_issues_naming_breach={sum(bool(named.search(str(x))) for x in notices)} of {len(notices)} issues {[x[1] for x in notices]}")
    print(f"RESULT e2e_service_calls_naming_breach={sum(bool(named.search(str(x))) for x in calls)} of {len(calls)} calls")
    print(f"RESULT e2e_events_naming_breach={sum(bool(named.search(str(x))) for x in fired)} of {len(fired)} events")

    # --- partial surfaces: what a user can see that mentions the fuse or the cold
    fuse = re.compile(r"(?<![a-z])fuse(?!d)", re.I)
    for k, row in snap.items():
        for p, v in row.items():
            found = sorted(set(re.findall(r"[\w ,']{0,30}(?<![a-z])fuse[\w ,']{0,30}", v, re.I)))
            if found:
                print(f"  fuse-mention {k} {p}: {found[:3]}")
    print(f"RESULT e2e_entities_mentioning_fuse={len(hits(fuse, snap.items()))} entities")
    plan = next(e for _, e in ents if type(e).__name__ == "SpaceHeatingPlanSensor").extra_state_attributes
    rooms = [p["room"] for p in plan.get("forecast", []) if p.get("room") is not None]
    print(f"RESULT partial_min_room_on_space_plan_sensor={min(rooms):.2f} degC")
    print(f"RESULT partial_entities_with_idle_fuse={len(hits(re.compile('idle_fuse'), snap.items()))} entities")

    # house alone at the fuse: cap 0 kW, the one case where a fuse reason is published
    full, fentry = solve(True, house=11.5)
    fsnap = snapshot(entities(full, fentry))
    print(f"RESULT saturated_breach={full.data['predictive_info'].get(KEY)} degC")
    print(f"RESULT saturated_entities_naming_breach={len(hits(named, fsnap.items()))} entities")
    print(f"RESULT saturated_entities_with_idle_fuse={len(hits(re.compile('idle_fuse'), fsnap.items()))} entities "
          f"{hits(re.compile('idle_fuse'), fsnap.items())}")
    print(f"RESULT saturated_issues={len(getattr(full.hass, 'issues', []))} count")

card = open("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", encoding="utf-8").read()
print(f"RESULT card_reads_power_cap_breach={card.count('power_cap_breach')} occurrences")
for e in sorted(errors):
    print("  property error:", e)
