"""D10 icon-translations (gold), every entity at max config.

Metric: violations = sum over the 91 entities of: no icons.json entity.<platform>.<key>
entry with a mdi: default; a class in the integration's own MRO defining `icon` or
`_attr_icon`, or a non-None _attr_icon on the instance; a state-icon key on an ENUM
sensor that is not one of its options, or a state-icon key on a non-ENUM sensor; a
climate preset_mode state-icon key that is not a preset the entity offers.
Key: the entity's translation_key/options/preset_modes delivered by async_setup_entry.
Also prints enum options with no state icon (informational: the rule does not require one).
Second metric: stateful_dc_frozen = binary sensors whose device class carries a state-dependent
icon in Home Assistant core (binary_sensor/icons.json: heat thermometer/fire, problem
check-circle/alert-circle, window window-closed/window-open, ...) and whose icons.json entry gives
a default with no `state` section, so the icon shown is the same in both states (the rule's info
box: a device-class icon in the same context should not be overwritten).
--perturb-states: give each such entry a state.off icon in memory -> stateful_dc_frozen 0.
Command: cd <repo> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g3_icon-translations.py [--perturb]
Expected at baseline: entities=91, violations=0, stateful_dc_frozen=4.
--perturb (liveness, in memory): drop icons.json sensor.plan_narrative and pin
  SwitchEntity _attr_icon on AwaySwitch -> violations 2.
Instrumented: every platform's async_setup_entry; switch.AwaySwitch.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g3_enum as G
from unittest import mock

G.header(__doc__)
PERTURB = "--perturb" in sys.argv
from heatpump_optimizer import switch as SW
patches = [mock.patch.object(SW.AwaySwitch, "_attr_icon", "mdi:airplane", create=True)] if PERTURB else []
for p in patches:
    p.start()
ents = G.collect_all()
ic = G.icons()
if PERTURB:
    del ic["entity"]["sensor"]["plan_narrative"]
print(f"RESULT entities={len(ents)}")
v, info = [], []
for p, e in ents:
    k = G.tkey(e)
    node = ic.get("entity", {}).get(p, {}).get(k)
    if not node or not re.match(r"^mdi:[a-z0-9-]+$", str(node.get("default", ""))):
        v.append(f"{p}:{k} no icons.json default")
        node = node or {}
    own = [c.__name__ for c in type(e).__mro__ if c.__module__.startswith("heatpump_optimizer")
           and ("icon" in c.__dict__ or "_attr_icon" in c.__dict__)]
    if own or getattr(e, "_attr_icon", None) is not None:
        v.append(f"{p}:{k} pins icon in code {own}")
    if p == "sensor":
        st = node.get("state") or {}
        if G.prop(e, "device_class") == "enum":
            opts = set(G.prop(e, "options") or [])
            v += [f"{p}:{k} state icon {s} not an option" for s in st if s not in opts]
            miss = sorted(opts - set(st))
            if miss:
                info.append(f"{k}: {len(miss)}/{len(opts)} options without a state icon")
        elif st:
            v.append(f"{p}:{k} state icons on a non-enum sensor {sorted(st)}")
    if p == "climate":
        st = ((node.get("state_attributes") or {}).get("preset_mode") or {}).get("state") or {}
        offered = set(G.prop(e, "preset_modes") or [])
        v += [f"climate:{k} preset icon {s} not offered" for s in st if s not in offered]
STATEFUL = {"battery", "battery_charging", "carbon_monoxide", "cold", "connectivity", "door", "garage_door",
            "gas", "heat", "light", "lock", "moisture", "motion", "moving", "occupancy", "opening", "plug",
            "power", "presence", "problem", "running", "safety", "smoke", "sound", "tamper", "update",
            "vibration", "window"}
if "--perturb-states" in sys.argv:
    for k, n in ic["entity"].get("binary_sensor", {}).items():
        n.setdefault("state", {"off": "mdi:check"})
frozen = []
for p, e in ents:
    if p != "binary_sensor":
        continue
    dc = G.prop(e, "device_class")
    node = ic.get("entity", {}).get(p, {}).get(G.tkey(e)) or {}
    if dc in STATEFUL and node.get("default") and not node.get("state"):
        frozen.append(f"{G.tkey(e)}[{dc}->{node['default']}]")
print("  binary sensors freezing a state-dependent device-class icon:", frozen)
print(f"RESULT stateful_dc_frozen={len(frozen)}")
for line in v:
    print("  VIOLATION", line)
for line in info:
    print("  info", line)
print(f"RESULT violations={len(v)}")
for p in patches:
    p.stop()
G.footer()
