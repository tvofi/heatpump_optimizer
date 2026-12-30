"""Counts the comments #4997 wrote, against the tree. Run in a tree with PYTHONPATH=tests/hastub:tests:custom_components."""
import dataclasses, math, re, pathlib, json
from heatpump_optimizer import optimizer as o, dhw_planner as d, coordinator as c, thermal_model as t, sysid as s
P=pathlib.Path("custom_components/heatpump_optimizer")
H=getattr(o,"_Horizon",None)
print("_Horizon fields", len(dataclasses.fields(H)) if H else None, "| text:", re.findall(r"These (\w+) fields",(P/"optimizer.py").read_text()))
print("DhwPlan fields", len(dataclasses.fields(d.DhwPlan)), "| text:", re.findall(r"The (\w+) keys",(P/"dhw_planner.py").read_text()))
print("ForecastArrays", len(c.ForecastArrays._fields), "| text:", re.findall(r"so the (\w+) series",(P/"coordinator.py").read_text()))
print("es(40)", round(t.saturation_vapor_pressure(40),2))
for f in ("optimizer.py","solve_pipeline.py","solve_gate.py"):
    for i,l in enumerate((P/f).read_text().splitlines(),1):
        if "candidates are scored as they stand" in l: print(f,i,l.strip())
for l in ("en","sv","de","fi","nb","da"):
    x=json.loads((P/f"translations/{l}.json").read_text())["options"]["step"]
    print(l,[k for k in x if "{learned_note}" in x[k].get("description","")])
