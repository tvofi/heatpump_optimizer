"""Every catalog the production code can ship: layout edges and validity over the configuration flags."""
import itertools, json, sys
sys.path[:0] = ["tests/hastub", "tests", "."]
from custom_components.heatpump_optimizer import topology as t
from custom_components.heatpump_optimizer.const import topology_layout_valid
out = []
for z, v, wp, w, coil, dhw, combi in itertools.product([0, 1], repeat=7):
    cat = []
    for l in t.LAYOUTS.values():
        cat.append({"key": l.key, "label": l.label, "requirement": l.requirement, "selectable": l.selectable,
                    "valid": bool(l.selectable and topology_layout_valid(l.key, two_zone=bool(z), throttling=bool(v), wood_probe=bool(wp))),
                    "edges": [list(e) for e in t.layout_edges(l.key, two_zone=bool(z), wood=bool(w), dhw_coil=bool(coil), dhw=bool(dhw), combi=bool(combi))]})
    s = json.dumps(cat)
    if s not in out:
        out.append(s)
print("[" + ",".join(out) + "]")
