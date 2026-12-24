"""D10 group C census: every entity every platform adds, under every topology.

Metric: per entity instance created by each platform's real async_setup_entry
over a real HeatPumpOptimizerCoordinator: count with unique_id None, duplicate
unique_ids, has_entity_name not True; and, after the coordinator's own
async_refresh fails (price source removed -> UpdateFailed), count of entities
still `available` (key: entity.available as HA reads it).
Run: PYTHONPATH=tests/hastub python3 <this file>   (from WT root)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, asyncio, logging, collections
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from datetime import timedelta
from heatpump_optimizer import const, sensor, binary_sensor, button, climate, switch, datetime as dtp
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
PLATS = {"sensor": sensor, "binary_sensor": binary_sensor, "button": button, "climate": climate, "switch": switch, "datetime": dtp}

def seed(hass):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1*(h % 4), 3)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))

BASE = {"price_source": "entity", "price_entity": "sensor.prices",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0}
TOPO = {
  "minimal": {},
  "dhw": {"dhw_tank_volume": 200.0},
  "two_zone": {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07},
  "all": {"dhw_tank_volume": 200.0, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0, "pv_enabled": True,
          "pv_peak_kw": 8.0, "pv_export_price": 0.3, "away_enabled": True, "external_heat_detection_enabled": True,
          "comfort_learning_enabled": True, "system_identification_enabled": True, "compressor_cycling_cost": 0.5},
  "rooms_duty_hybrid": {"dhw_tank_volume": 200.0, "room_temperature_entities": ["sensor.room1", "sensor.room2"],
          "pump_duty_mode": "observe", "hybrid_source_enabled": True},
}

def uid(e):
    return getattr(e, 'unique_id', None) if 'unique_id' in dir(type(e)) else getattr(e, '_attr_unique_id', None)

def build(extra, eid):
    hass = FakeHass(); seed(hass)
    entry = FakeEntry(data={**BASE, **extra}); entry.entry_id = eid
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    return hass, entry, coord

async def setup_all(hass, entry, coord):
    added = []
    for p, mod in PLATS.items():
        def add(ents, update_before_add=False, _p=p):
            for e in ents:
                e.hass = hass; added.append((_p, e))
        await mod.async_setup_entry(hass, entry, add)
    return added

async def main():
    tot = collections.Counter(); classes = set()
    for name, extra in TOPO.items():
        hass, entry, coord = build(extra, "E1")
        await coord.async_refresh()
        ok_before = coord.last_update_success
        added = await setup_all(hass, entry, coord)
        uids = [(p, uid(e)) for p, e in added]
        none = sum(1 for _, u in uids if not u)
        dup = len(uids) - len(set(uids))
        hen = sum(1 for _, e in added if getattr(e, "has_entity_name", getattr(e, "_attr_has_entity_name", None)) is not True)
        for p, e in added: classes.add((p, type(e).__name__))
        # second entry: ids must not collide across entries
        hass2, entry2, coord2 = build(extra, "E2"); added2 = await setup_all(hass2, entry2, coord2)
        cross = len(set(u for _, u in uids) & set(uid(e) for _, e in added2))
        # stability: rebuild same entry id -> same set
        hass3, entry3, coord3 = build(extra, "E1"); added3 = await setup_all(hass3, entry3, coord3)
        unstable = len(set(uids) ^ set((p, uid(e)) for p, e in added3))
        # key = unique_id less the "<entry_id>_" prefix; redundant when it names the domain, or IS / ENDS WITH the platform word
        redund = [(p, u) for p, u in uids if "heatpump_optimizer" in u.split("_", 1)[1] or u.split("_", 1)[1] == p or u.endswith("_" + p)]
        tot["redund"] += len(redund)
        if redund: print("   redundant:", redund)
        avail_ok = sum(1 for _, e in added if e.available)
        # coordinator failure through the real refresh: no price source at all
        hass.states.async_remove("sensor.prices") if hasattr(hass.states, "async_remove") else hass.states._states.pop("sensor.prices", None)
        coord._prices = []
        await coord.async_refresh()
        still = [(p, type(e).__name__) for p, e in added if e.available]
        print(f"TOPO {name}: entities={len(added)} refresh_ok={ok_before} unique_id_missing={none} dup={dup} cross_entry_collisions={cross} unstable={unstable} has_entity_name_not_true={hen} available_ok={avail_ok} last_update_success_after_fail={coord.last_update_success} still_available_after_fail={len(still)}")
        if still: print("   still available:", sorted(set(still)))
        for k, v in (("entities", len(added)), ("unique_id_missing", none), ("dup", dup), ("cross", cross), ("unstable", unstable), ("hen", hen), ("still", len(still))):
            tot[k] += v
    print("RESULT entity_classes_instantiated=%d" % len(classes))
    print("RESULT entity_instances_total=%d" % tot["entities"])
    print("RESULT unique_id_missing=%d" % tot["unique_id_missing"])
    print("RESULT unique_id_duplicates=%d" % tot["dup"])
    print("RESULT unique_id_cross_entry_collisions=%d" % tot["cross"])
    print("RESULT unique_id_unstable=%d" % tot["unstable"])
    print("RESULT unique_id_redundant_domain_or_platform=%d" % tot["redund"])
    print("RESULT has_entity_name_not_true=%d" % tot["hen"])
    print("RESULT available_after_coordinator_failure=%d" % tot["still"])
    print("CLASSES", sorted(classes))
asyncio.run(main())
