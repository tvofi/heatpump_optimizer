"""D10 entity-translations (gold), every entity at max config x every catalogue.

Metric: violations = sum over the 91 entities of: has_entity_name not True; no
_attr_translation_key; a non-None _attr_name; per catalogue (strings.json + every
translations/*.json) a missing/empty entity.<platform>.<key>.name; per catalogue a
missing state.<option> for every option of an ENUM sensor; per catalogue a missing
climate preset_mode state for a non-built-in preset. Key: the entity's own translation_key,
options and preset_modes as the real async_setup_entry delivers them.
Command: cd <repo> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g3_entity-translations.py [--perturb]
Expected at baseline: entities=91, catalogues=7, violations=0.
--perturb (liveness, in memory): drop sensor.plan_narrative.state.idle from translations/sv.json
  and give HeatPumpActionSensor an extra option -> violations 8 (1 + 7).
Instrumented: every platform's async_setup_entry; sensor.HeatPumpActionSensor options.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g3_enum as G
from unittest import mock

G.header(__doc__)
PERTURB = "--perturb" in sys.argv
from heatpump_optimizer import sensor as S
BUILTIN_PRESETS = {"none", "eco", "away", "boost", "comfort", "home", "sleep", "activity"}
ents = G.collect_all()
cats = G.catalogues()
if PERTURB:
    del cats["translations/sv.json"]["entity"]["sensor"]["plan_narrative"]["state"]["idle"]
    he = [e for p, e in ents if isinstance(e, S.HeatPumpActionSensor)][0]
    he._attr_options = list(G.prop(he, "options")) + ["planted_state"]
print(f"RESULT entities={len(ents)}")
print(f"RESULT catalogues={len(cats)}")
v = []
for p, e in ents:
    k = G.tkey(e)
    if G.prop(e, "has_entity_name") is not True:
        v.append(f"{p}:{k} has_entity_name")
    if not k:
        v.append(f"{p}:{getattr(e,'_attr_unique_id',None)} no translation_key")
    if getattr(e, "_attr_name", None) is not None:
        v.append(f"{p}:{k} literal _attr_name")
    for cn, c in cats.items():
        node = c.get("entity", {}).get(p, {}).get(k) or {}
        if not str(node.get("name") or "").strip():
            v.append(f"{cn} {p}:{k} name")
        if p == "sensor" and G.prop(e, "device_class") == "enum":
            for o in G.prop(e, "options") or []:
                if o not in (node.get("state") or {}):
                    v.append(f"{cn} {p}:{k} state {o}")
        if p == "climate":
            st = ((node.get("state_attributes") or {}).get("preset_mode") or {}).get("state") or {}
            for o in G.prop(e, "preset_modes") or []:
                if o not in BUILTIN_PRESETS and o not in st:
                    v.append(f"{cn} climate:{k} preset {o}")
for line in v:
    print("  VIOLATION", line)
print(f"RESULT enum_sensors={sum(1 for p,e in ents if p=='sensor' and G.prop(e,'device_class')=='enum')}")
print(f"RESULT violations={len(v)}")
G.footer()
