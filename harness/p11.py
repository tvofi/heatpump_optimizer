"""p11.py <tree>: which SIMPLIFY-P11 removals (d8302df5c8, as reviewed at 6dab17757c) does the tree hold? Reads signatures from the source."""
import ast, sys
R = sys.argv[1] + "/custom_components/heatpump_optimizer/"
src = lambda f: open(R + f, encoding="utf-8").read()
def params(f, name): return [[a.arg for a in n.args.posonlyargs + n.args.args + n.args.kwonlyargs] for n in ast.walk(ast.parse(src(f))) if isinstance(n, ast.FunctionDef) and n.name == name]
print("away.py signatures that keep comfort_temp beside comfort_at:", src("away.py").count("    comfort_temp: float,"))
print("away.py keeps `or DEFAULT_AWAY_TEMPERATURE`:", "or DEFAULT_AWAY_TEMPERATURE" in src("away.py"))
print("heat_energy.unplanned_charge takes capacity_kwh_per_c:", any("capacity_kwh_per_c" in p for p in params("heat_energy.py", "unplanned_charge")))
print("valve_store.single_valve_rates keeps pump_kw=None:", "pump_kw: Any = None" in src("valve_store.py"))
print("ThermalParameters.buffer_modelled property present:", "def buffer_modelled" in src("thermal_model.py"))
print("done: fully_metered gone:", "fully_metered" not in src("thermal_model.py"), "| tank_law gone:", "tank_law" not in src("thermal_model.py"), "| _wood_share_vec gone:", "_wood_share_vec" not in src("valve_store.py"))
