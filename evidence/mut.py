import subprocess, sys, pathlib, os
WT = pathlib.Path(sys.argv[1]); P = "custom_components/heatpump_optimizer/"
M = [
 ("prior1 _watch_lift lift_factor->flow_lift_factor", "coordinator.py", "coord._thermal_model.lift_factor(", "coord._thermal_model.flow_lift_factor("),
 ("prior2 _watch_lift tag -> 'lift'", "coordinator.py", "supply)), cop_law.lift_curve(ctx._thermal_params.cop_map)", "supply)), \"lift\""),
 ("prior2b lift_curve always 'lift'", "cop_law.py", 'return "lift" if cop_map is None else "maplift"', 'return "lift"'),
 ("prior3 maplift dropped from baseline tags", "cop_law.py", ', "maplift": "maplift"}', '}'),
 ("prior4 law_moved save trigger dropped", "coordinator.py", ' or cop_law.law_moved(stored, getattr(self, "_ctx", self)._thermal_params.cop_map)', ''),
 ("prior5 basis_view dropped", "coordinator.py", "**cop_law.basis_view(ctx._thermal_params.cop_map),", ""),
 ("prior6 sensor basis attribute dropped", "sensor.py", '**({"basis": data["cop_basis"]} if "cop_basis" in data else {}),', ''),
 ("prior7 parse_map comment skip dropped", "cop_law.py", ' and not ln.strip().startswith("#")', ''),
 ("new carnot clamp floor dropped", "cop_law.py", "t_out = (low if t_out_c < low else rating_c if t_out_c > rating_c else t_out_c) + 273.15", "t_out = (rating_c if t_out_c > rating_c else t_out_c) + 273.15"),
 ("new carnot clamp cap dropped", "cop_law.py", "t_out = (low if t_out_c < low else rating_c if t_out_c > rating_c else t_out_c) + 273.15", "t_out = (low if t_out_c < low else t_out_c) + 273.15"),
 ("new baseline_key dhw spelled 'True'", "cop_law.py", "{'dhw' if bucket[1] is True else bucket[1]}", "{bucket[1]}"),
 ("new map_errors returns {}", "cop_law.py", "        return {field: err.key}", "        return {}"),
 ("new batch ratio passes rating=out_i", "thermal_model.py", "cop_law.carnot_ratio(p.cop_reference_temp, out_i, T_buf, ref)", "cop_law.carnot_ratio(out_i, out_i, T_buf, ref)"),
 ("new scalar ratio passes rating=outdoor", "thermal_model.py", "cop_law.carnot_ratio(self.params.cop_reference_temp, outdoor_temp, flow_temp, ref, max)", "cop_law.carnot_ratio(outdoor_temp, outdoor_temp, flow_temp, ref, max)"),
]
scripts = sys.argv[2].split(",")
env = dict(os.environ, PYTHONPATH="tests/hastub")
for name, f, old, new in M:
    path = WT / P / f; src = path.read_text()
    n = src.count(old)
    if n != 1:
        print(f"SKIP {name}: anchor count {n}", flush=True); continue
    path.write_text(src.replace(old, new))
    try:
        res = []
        for s in scripts:
            r = subprocess.run([sys.executable, s], cwd=WT, env=env, capture_output=True, text=True, timeout=1200)
            res.append(f"{s}:rc={r.returncode}")
        killed = any(not x.endswith("rc=0") for x in res)
        print(("KILLED " if killed else "SURVIVED ") + name + " :: " + " ".join(res), flush=True)
    finally:
        path.write_text(src)
