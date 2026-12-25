"""Applies the proposed cuts to a scratch tree at batch D's head. usage: python3 apply_cuts.py <tree>"""
import re, sys
P = sys.argv[1] + "/custom_components/heatpump_optimizer/"
def edit(f, pairs):
    s = open(P + f).read(); before = s.count("\n")
    for a, b, n in pairs:
        assert s.count(a) == n, (f, a, s.count(a)); s = s.replace(a, b)
    open(P + f, "w").write(s); print(f, "lines", before, "->", s.count("\n"))
def drop_def(f, name, indent=""):
    s = open(P + f).read()
    m = re.search(rf"(?ms)^{indent}def {name}\(.*?(?=^{indent}(?:def |class |@|#|[A-Za-z_])|\Z)", s); assert m, name
    open(P + f, "w").write(s[:m.start()] + s[m.end():]); print(f, "drops", name, m.group(0).count("\n"))
# 1 combi_tank_active already holds dhw_combi_tank_enabled
edit("thermal_model.py", [("(self.dhw_combi_tank_enabled and self.combi_tank_active)", "self.combi_tank_active", 2),
                          ("combi = self.dhw_combi_tank_enabled and self.combi_tank_active", "combi = self.combi_tank_active", 1)])
# 2 one demand rule: the zone table's, at one zone as at several
edit("optimizer.py", [("""    if isinstance(target, tuple) or model.params.several_zones:
        return thermostat_demand_kw(model, state, target, weather, dt)
    return _thermostat_demand_single(model, state, target, *weather, dt, k_slab)""",
                       "    return thermostat_demand_kw(model, state, target, weather, dt)", 1)])
drop_def("optimizer.py", "_thermostat_demand_single")
# 3 the gain order of one zone
edit("zone_solver.py", [("    return [(u, b, a) for u, a, b in rows] if len(rows) == 1 else rows", "    return rows", 1)])
# 4 the starts anchor on the booked reference; a second argument leaves this cut out
if len(sys.argv) < 3:
    edit("optimizer.py", [("self._start_anchor(baseline_power, weather, initial_state, dt, comfort_targets)", "baseline_power", 2)])
    drop_def("optimizer.py", "_start_anchor", "    ")
