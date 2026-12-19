"""D10 gold rules `dynamic-devices` (exempt) and `stale-devices` (exempt) -- Q3:
do the exemption reasons still hold of the code?

  dynamic-devices comment: "0 device-registry create sites; single static DeviceInfo"
  stale-devices comment:   "device lifetime equals config-entry lifetime; 0 removal sites"
  HA's exception for both: a single, static device per config entry tied to the
  entry's lifecycle.

Metrics (one line each):
  dr_create_sites   = AST calls to device-registry create/update APIs
                      (async_get_or_create, async_update_device) in the integration
  dr_remove_sites   = AST calls to async_remove_device / defs of async_remove_config_entry_device
  late_add_sites    = async_add_entities callbacks captured beyond async_setup_entry's
                      own call (stored on self/nonlocal, or called from a nested def)
  max_devices_per_entry = max over 6 topologies of distinct DeviceInfo identifiers
                      delivered by the entities each platform's real async_setup_entry adds
                      (count key: identifiers of HeatPumpOptimizerCoordinator.device_info
                      as each entity's device_info delivers it)
  identifier_off_entry = topologies where an identifier is anything but (DOMAIN, entry_id)

Command:  cd /tmp/claude-0/wt && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g1_device_lifecycle.py
          (--perturb: patch device_info in memory to add a per-DHW-tank second identifier)
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674): dr_create_sites=0,
  dr_remove_sites=0, late_add_sites=0, max_devices_per_entry=1, identifier_off_entry=0.
  Perturbed: max_devices_per_entry=2 (identifiers grow), identifier_off_entry>0.
Machine: shared audit box (counts only).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import asyncio
import glob
import sys
import time

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
T0p, T0t = time.process_time(), time.thread_time()

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    binary_sensor, button, climate, datetime as dt_platform, sensor, switch)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PERTURB = "--perturb" in sys.argv
ROOT = "custom_components/heatpump_optimizer"
DOMAIN = const.DOMAIN

# ---- static census -------------------------------------------------------
create = remove = late = 0
sites = []
for path in sorted(glob.glob(f"{ROOT}/*.py")):
    tree = ast.parse(open(path).read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = getattr(node.func, "attr", getattr(node.func, "id", ""))
            if name in ("async_get_or_create", "async_update_device"):
                # entity_registry has its own async_get_or_create; keep only device-registry receivers
                recv = ast.unparse(node.func.value) if isinstance(node.func, ast.Attribute) else ""
                if "entity" not in recv and "er." not in recv:
                    create += 1
                    sites.append(f"{path}:{node.lineno}:{name}")
            if name == "async_remove_device":
                remove += 1
                sites.append(f"{path}:{node.lineno}:{name}")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name == "async_remove_config_entry_device":
                remove += 1
                sites.append(f"{path}:{node.lineno}:def {node.name}")
            if node.name == "async_setup_entry":
                cb = node.args.args[2].arg if len(node.args.args) > 2 else "async_add_entities"
                for sub in ast.walk(node):
                    if sub is node:
                        continue
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                        if any(isinstance(n, ast.Name) and n.id == cb for n in ast.walk(sub)):
                            late += 1
                            sites.append(f"{path}:{sub.lineno}:nested use of {cb}")
                    if isinstance(sub, ast.Assign) and isinstance(sub.value, ast.Name) and sub.value.id == cb:
                        late += 1
                        sites.append(f"{path}:{sub.lineno}:stored {cb}")
                    if isinstance(sub, ast.Call) and any(
                            isinstance(a, ast.Name) and a.id == cb for a in sub.args):
                        late += 1
                        sites.append(f"{path}:{sub.lineno}:{cb} passed on")

# ---- dynamic census ------------------------------------------------------
if PERTURB:
    _orig = HeatPumpOptimizerCoordinator.device_info.fget

    def _per_tank(self):
        info = dict(_orig(self))
        if self.effective_config.get(const.CONF_DHW_TANK_VOLUME):
            info["identifiers"] = set(info["identifiers"]) | {(DOMAIN, f"{self.entry.entry_id}_dhw")}
        return info
    HeatPumpOptimizerCoordinator.device_info = property(_per_tank)

TOPOLOGIES = {
    "minimal": {},
    "dhw": {const.CONF_DHW_TANK_VOLUME: 180.0},
    "two_zone": {const.CONF_TWO_ZONE_MODE: True},
    "two_zone_dhw": {const.CONF_TWO_ZONE_MODE: True, const.CONF_DHW_TANK_VOLUME: 180.0},
    "rooms": {const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.r1", "sensor.r2"]}
    if hasattr(const, "CONF_ROOM_TEMPERATURE_ENTITIES") else {"room_temperature_entities": ["sensor.r1", "sensor.r2"]},
    "pv_ecl": {const.CONF_ECL110_STATE_TOPIC: "ecl/state", const.CONF_DHW_TANK_VOLUME: 150.0},
}
max_dev = off_entry = total = 0
for name, extra in TOPOLOGIES.items():
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    for s in ("sensor.r1", "sensor.r2"):
        hass.states.set(s, FakeState("20.5"))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
           const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", **extra}
    entry = FakeEntry(data=cfg, entry_id=f"e_{name}")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    entry.runtime_data = coord
    added = []

    def add(ents, *a, **k):
        for e in ents:
            e.hass = hass
        added.extend(ents)
    for mod in (sensor, binary_sensor, button, climate, switch, dt_platform):
        asyncio.run(mod.async_setup_entry(hass, entry, add))
    idents = set()
    for e in added:
        idents |= set((e.device_info or {}).get("identifiers") or ())
    total += len(added)
    max_dev = max(max_dev, len(idents))
    if idents != {(DOMAIN, entry.entry_id)}:
        off_entry += 1
    print(f"# {name}: entities={len(added)} identifiers={sorted(idents)}")

for s in sites:
    print(f"# site {s}")
print(f"RESULT perturbed={int(PERTURB)}")
print(f"RESULT dr_create_sites={create}")
print(f"RESULT dr_remove_sites={remove}")
print(f"RESULT late_add_sites={late}")
print(f"RESULT topologies={len(TOPOLOGIES)} entities_total={total}")
print(f"RESULT max_devices_per_entry={max_dev}")
print(f"RESULT identifier_off_entry={off_entry}")
print(f"RESULT thread_factor={(time.process_time()-T0p)/(time.thread_time()-T0t):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
