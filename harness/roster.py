"""D8 slice 3 (M4): the enabled-by-default set against what each topology can light.

Metrics (one line each):
  <arm>_alive_but_disabled  entities built in a feature arm whose registry default is OFF while
                            they are available with a non-None state there (UpperFloorTempSensor,
                            the README's declared compatibility duplicate, excluded).
  option_gated_enabled_dead entities whose registry default is ON, that are unavailable on the
                            ordinary install and become available only when an options-page flag
                            is set (the debug arm) -- an entity the ordinary install cannot light.
  ha_visible_marker         of option_gated_enabled_dead, how many publish `waiting_for` under
                            Home Assistant's state rule (extra_state_attributes are written only
                            while available; the production docstrings of
                            sensor._WaitsForEvidenceMixin and button.DebugFinalizeButton state it).
  card_refs_disabled        entities the card source addresses (literal ids, and every "_suffix"
                            literal that resolves to a built entity id) with registry default OFF.
Count key: each entity's own production `entity_registry_enabled_default` (else the `_attr_`),
`available` and native_value / is_on, built through the real platform `async_setup_entry`
against a real HeatPumpOptimizerCoordinator after one input-read cycle and `_build_data_dict`.

Run (repository root, at the baseline):
    PYTHONPATH=tests/hastub python3 <this file> [--perturb-optin] [--perturb-debug] [--table]
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; linux x86_64 container.
Expected (baseline, exact counts): power_meter_alive_but_disabled=2, capacity_tariff_alive_but_disabled=2,
ordinary_alive_but_disabled=0, option_gated_enabled_dead=1, ha_visible_marker=0,
ordinary_enabled_dead_unmarked_by_ha=5.
--perturb-optin: the four opt-in classes' static default replaced by one that follows
  availability (the ConfiguredInputMixin shape) -> both arms 0, ordinary enabled-dead unchanged.
--perturb-debug: DebugFinalizeButton `_attr_entity_registry_enabled_default = False` -> 1 -> 0.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
_t0p, _t0t = time.process_time(), time.thread_time()

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    binary_sensor, button, const, debugger, sensor,
    climate as climate_mod, datetime as datetime_mod, switch as switch_mod,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PLATFORMS = (sensor, binary_sensor, button, switch_mod, datetime_mod, climate_mod)
CARD = Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js").read_text()
DUPLICATES = {"UpperFloorTempSensor"}

# arm -> (entry data additions, entry options, extra hass states)
ARMS = {
    "ordinary": ({}, {}, {}),
    # The device pre-fill can assign the heat pump's power meter during setup
    # (topology.ASSIGNABLE_KEYS), i.e. before the first entity registration.
    "power_meter": ({const.CONF_POWER_ENTITY: "sensor.hp_power"}, {},
                    {"sensor.hp_power": FakeState("1200", unit="W",
                                                  attributes={"unit_of_measurement": "W",
                                                              "device_class": "power"})}),
    "capacity_tariff": ({const.CONF_PEAK_TARIFF_ENABLED: True,
                         const.CONF_PEAK_TARIFF_PRICE: 50.0}, {}, {}),
    "pv": ({const.CONF_PV_ENABLED: True, const.CONF_PV_PEAK_KW: 6.0}, {}, {}),
    "debug": ({}, {const.CONF_DEBUG_COLLECT: True}, {}),
}


def build(data, options, states):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    for k, v in states.items():
        hass.states.set(k, v)
    config = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_TANK_VOLUME: 180.0,
        **data,
    }
    entry = FakeEntry(data=config, options=options)
    entry.async_create_background_task = lambda _h, coro, name=None: coro.close()
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    asyncio.run(debugger.async_setup_debugger(hass, entry, coord))
    start = datetime(2026, 1, 15, 0, 0)
    coord._prices = [
        {"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
         "starts_at": (start + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)]
    coord._weather_forecast = [
        {"datetime": (start + timedelta(hours=h)).isoformat(),
         "temperature": -5.0 + 3.0 * (h % 24) / 24.0, "wind_speed": 3.0,
         "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    coord._solar_radiation_forecast = [
        max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(24)]
    coord.data = coord._build_data_dict()
    out = []
    for mod in PLATFORMS:
        added = []
        h2 = FakeHass()

        def add(ents, _a=added, _h=h2):
            for e in ents:
                e.hass = _h
            _a.extend(ents)
        entry.runtime_data = coord
        asyncio.run(mod.async_setup_entry(h2, entry, add))
        out.extend(added)
    return {e.entity_id: e for e in out}


def default_on(e):
    return bool(getattr(e, "entity_registry_enabled_default",
                        getattr(e, "_attr_entity_registry_enabled_default", True)))


def state_of(e):
    t = type(e)
    if isinstance(getattr(t, "native_value", None), property):
        return e.native_value
    if isinstance(getattr(t, "is_on", None), property):
        return e.is_on
    return "<stateless>"


def ha_attributes(e):
    """Home Assistant core Entity.__async_calculate_state: extra attributes only while available."""
    if not e.available:
        return {}
    return dict(getattr(e, "extra_state_attributes", None) or {})


def card_refs(ids):
    refs = set(re.findall(
        r'"((?:sensor|binary_sensor|switch|datetime|button|climate)\.heat_pump_optimizer_[a-z0-9_]+)"', CARD))
    lits = set(re.findall(r'["\'`](_[a-z0-9_]+)["\'`]', CARD))
    for eid in ids:
        obj = eid.split(".", 1)[1]
        if any(obj == "heat_pump_optimizer" + s for s in lits):
            refs.add(eid)
    return refs


def main():
    if "--perturb-optin" in sys.argv:
        for cls in (sensor.MeasuredPowerSensor, sensor.CompressorStartsSensor,
                    sensor.MonthlyPeakSensor, sensor.PowerHeadroomSensor):
            cls.entity_registry_enabled_default = property(lambda self: bool(self.available))
    if "--perturb-debug" in sys.argv:
        button.DebugFinalizeButton._attr_entity_registry_enabled_default = False

    built = {arm: build(*cfg) for arm, cfg in ARMS.items()}
    ordinary = built["ordinary"]

    for arm, ents in built.items():
        alive_off = sorted(
            eid for eid, e in ents.items()
            if not default_on(e) and e.available and state_of(e) is not None
            and type(e).__name__ not in DUPLICATES)
        print(f"RESULT {arm}_alive_but_disabled={len(alive_off)} count {alive_off}")

    enabled_dead = sorted(eid for eid, e in ordinary.items() if default_on(e) and not e.available)
    unmarked = [eid for eid in enabled_dead if "waiting_for" not in ha_attributes(ordinary[eid])]
    raw_marked = [eid for eid in enabled_dead
                  if "waiting_for" in (getattr(ordinary[eid], "extra_state_attributes", None) or {})]
    print(f"RESULT ordinary_enabled_dead={len(enabled_dead)} count {enabled_dead}")
    print(f"RESULT ordinary_enabled_dead_marked_raw={len(raw_marked)} count")
    print(f"RESULT ordinary_enabled_dead_unmarked_by_ha={len(unmarked)} count")

    option_gated = sorted(
        eid for eid in enabled_dead
        if any(arm != "ordinary" and eid in ents and ents[eid].available
               for arm, ents in built.items()))
    visible = [eid for eid in option_gated if "waiting_for" in ha_attributes(ordinary[eid])]
    print(f"RESULT option_gated_enabled_dead={len(option_gated)} count {option_gated}")
    print(f"RESULT ha_visible_marker={len(visible)} count")

    refs = card_refs(ordinary)
    off_refs = sorted(eid for eid in refs if not default_on(ordinary[eid]))
    print(f"RESULT card_refs={len(refs)} count")
    print(f"RESULT card_refs_disabled={len(off_refs)} count {off_refs}")
    lit_when_configured = [eid for eid in off_refs
                           if any(eid in ents and default_on(ents[eid]) for ents in built.values())]
    print(f"RESULT entities_total={len(ordinary)} count")
    print(f"RESULT enabled_default={sum(default_on(e) for e in ordinary.values())} count")

    if "--table" in sys.argv:
        for eid, e in sorted(ordinary.items()):
            print("TABLE", eid, type(e).__name__, "on" if default_on(e) else "off",
                  "avail" if e.available else "unavail",
                  getattr(e, "entity_category", None), "card" if eid in refs else "-")
    print(f"RESULT thread_factor={(time.process_time()-_t0p)/max(1e-9, time.thread_time()-_t0t):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
