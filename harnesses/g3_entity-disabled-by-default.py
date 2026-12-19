"""D10 entity-disabled-by-default (gold), every entity.

Metric: disabled_default = entities (max config) whose registry default
(entity_registry_enabled_default property, else _attr_, else True) is False; plus
enabled_diagnostic = enabled-by-default DIAGNOSTIC entities (informational: the rule names
no hard criterion of popularity, so these are listed, not counted as violations).
(The ordinary-install 'enabled, unavailable, no waiting_for' census is tests/entities.py #1335's,
which needs a first solve; not re-derived here -- see gaps.)
Command: cd <repo> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g3_entity-disabled-by-default.py [--perturb]
Expected at baseline: entities=91, disabled_default=20, enabled_diagnostic=18.
--perturb: WoodBurnAdvisorSensor._attr_entity_registry_enabled_default=True (an opt-in advisor
  enabled) -> disabled_default 19, enabled_diagnostic 19 (harness liveness).
Instrumented: every platform's async_setup_entry; entity.DHWEntityMixin.entity_registry_enabled_default.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g3_enum as G
from unittest import mock

G.header(__doc__)
from heatpump_optimizer import sensor as S, const
patches = []
if "--perturb" in sys.argv:
    patches = [mock.patch.object(S.WoodBurnAdvisorSensor, "_attr_entity_registry_enabled_default", True)]
for p in patches:
    p.start()


def enabled(e):
    v = G.prop(e, "entity_registry_enabled_default")
    return True if v is None else bool(v)


ents = G.collect_all()
print(f"RESULT entities={len(ents)}")
dis = [f"{p}:{G.tkey(e)}" for p, e in ents if not enabled(e)]
print("  disabled by default:", dis)
print(f"RESULT disabled_default={len(dis)}")
ed = [f"{p}:{G.tkey(e)}" for p, e in ents if enabled(e) and str(G.prop(e, 'entity_category')) == 'diagnostic']
print("  enabled diagnostic entities (judgement, not counted as violations):", ed)
print(f"RESULT enabled_diagnostic={len(ed)}")
for p in patches:
    p.stop()
G.footer()
