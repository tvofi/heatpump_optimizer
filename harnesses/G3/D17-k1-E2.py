"""Lens-2 harness for D17-k1-E2 (independent).
Promise: strings.json options.step.factory_reset.description, Settings: "Your sensors and other
  assigned entities, the zones and emitters, the hot water tank, valve and furnace layout, the
  price source and the main fuse are kept, so the optimizer stays connected to your house."
  docs/configuration.md:1681-1686 "every assigned entity ... the hot-water tank, valve and
  wood-furnace layout".
Setup (differs from the finder's): room-side source on slot B, an INSTANT kind (air-to-air) with a
  power entity and a flag, plus slot A stored kind (masonry) with a surface entity only; a combi
  tank of type set explicitly. Scope Settings through the options flow.
Metrics: (1) room_source_inputs_lost = number of assigned room-source entities whose live reading
  feeds the model before (room_source.read_entity_keys on the coordinator's effective config,
  the production list of what the model reads) and not after; (2) room_source_slots_lost = active
  slots (room_source.specs) before minus after; (3) combi layout keys changed
  (ThermalParameters.dhw_combi_tank_enabled, the stored dhw_combi_tank_type); plus control: an
  assigned entity outside room source (outdoor sensor) and the mixing valve mode.
"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _l2_reset import *  # noqa
from heatpump_optimizer import room_source, mixing_valve

MODE = sorted(mixing_valve.THROTTLING_MODES)[0]
CFG = {**BASE, const.CONF_DHW_TANK_VOLUME: 250.0,
       const.CONF_ROOM_SOURCE_A_KIND: "masonry", const.CONF_ROOM_SOURCE_A_ZONE: "both",
       const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.mason_surf",
       const.CONF_ROOM_SOURCE_B_KIND: "air-to-air", const.CONF_ROOM_SOURCE_B_ZONE: "both",
       const.CONF_ROOM_SOURCE_B_POWER_ENTITY: "sensor.a2a_power",
       const.CONF_ROOM_SOURCE_B_FLAG_ENTITY: "binary_sensor.a2a_on",
       const.CONF_DHW_COMBI_TANK_ENABLED: True, const.CONF_DHW_COMBI_TANK_TYPE: "tank_in_tank",
       const.CONF_MIXING_VALVE_MODE: MODE, const.CONF_BUFFER_TANK_VOLUME: 400.0}
STATES = (("sensor.mason_surf", "55"), ("sensor.a2a_power", "1.2"), ("binary_sensor.a2a_on", "on"))

def eff(c, k):
    e = c.effective_config
    return e.get(k) if hasattr(e, "get") else getattr(e, k, None)

async def main():
    valid_types = getattr(const, "DHW_COMBI_TANK_TYPES", None)
    if valid_types and "tank_in_tank" not in valid_types:
        CFG[const.CONF_DHW_COMBI_TANK_TYPE] = sorted(t for t in valid_types if t != const.DEFAULT_DHW_COMBI_TANK_TYPE)[0]
    old, new, res, entry = await reset(CFG, "settings", "l2e2", STATES)
    print(f"# reset result: {res.get('type')} {res.get('reason')}")
    kb, ka = room_source.read_entity_keys(old.effective_config), room_source.read_entity_keys(new.effective_config)
    stored = {**entry.data, **entry.options}
    assigned_lost = sorted(k for k in kb - ka if stored.get(k))
    sb = sorted(s.slot for s in room_source.specs(old.effective_config)); sa = sorted(s.slot for s in room_source.specs(new.effective_config))
    print(f"# room-source inputs read before={sorted(kb)} after={sorted(ka)}; still assigned but unread={assigned_lost}")
    print(f"# active slots before={sb} after={sa}")
    pb, pa = old._ctx._thermal_params, new._ctx._thermal_params
    combi = [("dhw_combi_tank_enabled", pb.dhw_combi_tank_enabled, pa.dhw_combi_tank_enabled),
             ("dhw_combi_tank_type", eff(old, const.CONF_DHW_COMBI_TANK_TYPE), eff(new, const.CONF_DHW_COMBI_TANK_TYPE)),
             ("combi_tank_active", pb.combi_tank_active, pa.combi_tank_active)]
    for n, b, a in combi:
        print(f"# {n}: {b!r} -> {a!r}")
    print(f"# context: buffer_tank_volume {pb.buffer_tank_volume} -> {pa.buffer_tank_volume}")
    ctrl = [(k, eff(old, k), eff(new, k)) for k in (const.CONF_OUTDOOR_TEMP_ENTITY, const.CONF_MIXING_VALVE_MODE)]
    print(f"# control: {ctrl}")
    print(f"RESULT room_source_inputs_lost={len(assigned_lost)} of {len(kb)}")
    print(f"RESULT room_source_slots_lost={len(set(sb) - set(sa))} of {len(sb)}")
    print(f"RESULT combi_layout_keys_changed={sum(1 for n, b, a in combi[:2] if b != a)} of 2")
    print(f"RESULT control_changed={sum(1 for _, b, a in ctrl if b != a)}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")

asyncio.run(main())
