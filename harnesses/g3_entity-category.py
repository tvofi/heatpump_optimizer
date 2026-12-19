"""D10 entity-category (gold), every entity at the maximal feature configuration.

Metric: learner_maintenance_buttons_uncategorised = button entities, of those the real
button.async_setup_entry adds, whose translation key is a learner reset or the debug
finalize (^learning_(reset|finalize)_) and whose public entity_category is None.
Key: the entity's public entity_category read through the stub's Entity property.
Also prints per-platform counts of uncategorised entities (informational).
Command: cd <repo> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g3_entity-category.py [--perturb]
Expected at baseline: entities=91, learner_maintenance_buttons_uncategorised=3 (+-0).
--perturb: ResetComfortWeightButton/ResetHeatLossButton._attr_entity_category=CONFIG,
  DebugFinalizeButton._attr_entity_category=DIAGNOSTIC -> 0.
Null control: sensor_config_category=0 (HA forbids CONFIG on sensors; must stay 0 in both arms).
Instrumented: heatpump_optimizer.button:async_setup_entry and the three button classes.
Machine: shared audit box (counts only).
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g3_enum as G
from unittest import mock

G.header(__doc__)
from heatpump_optimizer import button as B
from homeassistant.helpers.entity import EntityCategory as EC
patches = []
if "--perturb" in sys.argv:
    patches = [mock.patch.object(B.ResetComfortWeightButton, "_attr_entity_category", EC.CONFIG, create=True),
               mock.patch.object(B.ResetHeatLossButton, "_attr_entity_category", EC.CONFIG, create=True),
               mock.patch.object(B.DebugFinalizeButton, "_attr_entity_category", EC.DIAGNOSTIC, create=True)]
for p in patches:
    p.start()
ents = G.collect_all()
print(f"RESULT entities={len(ents)}")
by = {}
for p, e in ents:
    c = G.prop(e, "entity_category")
    by.setdefault(p, {}).setdefault(str(c), []).append(G.tkey(e))
for p, d in by.items():
    for c, ks in d.items():
        print(f"  {p} category={c}: {len(ks)} {ks if p != 'sensor' or c != 'None' else ''}")
bad = [G.tkey(e) for p, e in ents if p == "button" and re.match(r"^learning_(reset|finalize)_", G.tkey(e) or "")
       and G.prop(e, "entity_category") is None]
print("  learner-maintenance buttons without a category:", bad)
print(f"RESULT learner_maintenance_buttons_uncategorised={len(bad)}")
print(f"RESULT sensor_config_category={sum(1 for p, e in ents if p in ('sensor','binary_sensor') and str(G.prop(e,'entity_category'))=='config')}")
print(f"RESULT uncategorised_total={sum(1 for p, e in ents if G.prop(e,'entity_category') is None)}")
for p in patches:
    p.stop()
G.footer()
