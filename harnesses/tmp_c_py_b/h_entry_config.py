#!/usr/bin/env python3
"""Harness (entry_config.py _WIRING): each reset reason that states a fact about a default, read against the code.
Run from a tree root: PYTHONPATH=tests/hastub:. python3 <this> ; prints RESULT false_rows=<n>.
Rows: fuse (CONF_MAIN_FUSE_A), solar (CONF_SOLAR_FORECAST_SOURCE); null control: the DHW pin's presence claim."""
import ast
from pathlib import Path
from custom_components.heatpump_optimizer import const, entry_config as e, thermal_model as tm

reasons = {**e._WIRING, **dict(e.FACTORY_PINNED)}
rows = []

# fuse: text says a default ARMS the fuse guard; code: the default fuse yields fuse_kw() (None = guard unarmed)
txt = reasons[const.CONF_MAIN_FUSE_A]
says_arms = "default arms the fuse guard" in txt
armed_by_default = e.EntryConfig.from_mapping({}).fuse_kw() is not None
rows.append(("fuse", says_arms and not armed_by_default, f"says_arms={says_arms} default_fuse_kw_armed={armed_by_default}"))

# solar: text says the source's default leaves an assigned radiation sensor unread; code: is the read gated by the source?
txt = reasons[const.CONF_SOLAR_FORECAST_SOURCE]
says_unread = "leave an assigned radiation sensor unread" in txt
tree = ast.parse(Path("custom_components/heatpump_optimizer/coordinator.py").read_text())
gated = []
def walk(node, stack):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "read" \
            and node.args and isinstance(node.args[0], ast.Name) and node.args[0].id == "CONF_SOLAR_RADIATION_ENTITY":
        gated.append(any(isinstance(n, ast.If) and "solar_forecast_source" in ast.unparse(n.test) for n in stack))
    for c in ast.iter_child_nodes(node):
        walk(c, stack + [node])
walk(tree, [])
read_ungated = bool(gated) and not any(gated)
rows.append(("solar", says_unread and read_ungated, f"says_unread={says_unread} reads={len(gated)} gated={gated}"))

# null control: the DHW pin says the tank's presence is implied by its settings
txt = reasons[const.CONF_DHW_ENABLED]
null_false = not ("implied by its settings" in txt and tm.dhw_enabled_from_config({const.CONF_DHW_TEMP_ENTITY: "sensor.t"}))
for name, bad, why in rows:
    print(f"{name}: {'FALSE' if bad else 'ok'} ({why})")
print(f"null control (dhw presence): {'FALSE' if null_false else 'ok'}")
print(f"RESULT false_rows={sum(1 for _n, b, _w in rows if b)}")
