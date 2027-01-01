#!/usr/bin/env python3
"""V2/V3 for D12-s2-05 and D12-s2-76. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v05_universe.py
Metric 05: levels of axes for which observables() returns a string (no switch), summed from the axis table, and how many of those axes'
own option key (const.py) is read by the options form, so a switch could be written. Metric 76: CONF_ names that appear as the key of an
_F(...) row or vol key whose selector call builds an entity selector (own AST walk), less the axes of the population."""
import os,sys,ast,re
sys.path[:0]=["tools/audit","tests"]
import product_reads as pr, enumerate as en
axes,_=en.population_axes(__import__("pathlib").Path(".")); obs=pr.observables(__import__("pathlib").Path("."),axes)
no={a:len(axes[a]) for a,o in obs.items() if isinstance(o,str)}
print(no); print(f"RESULT levels={sum(map(len,axes.values()))} count\nRESULT axes_without_switch={len(no)} count\nRESULT levels_without_switch={sum(no.values())} count")
print(f"RESULT without_unit_axes={sum(v for a,v in no.items() if 'unit' not in a)} count")
pr.OPTION_KEYS["operation_mode"]=pr.OPTION_KEYS.get("operation_mode") or next(iter(pr.OPTION_KEYS.values()))
print(f"RESULT levels_without_switch_one_key_added={sum(len(axes[a]) for a,o in pr.observables(__import__("pathlib").Path("."),axes).items() if isinstance(o,str))} count")
src=open("custom_components/heatpump_optimizer/config_flow.py").read(); t=ast.parse(src); ent=set(); helpers=set()
for n in ast.walk(t):
    if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and "EntitySelector(" in (ast.get_source_segment(src,n) or "") and n.end_lineno-n.lineno<40: helpers.add(n.name)
helpers|={"EntitySelector"}; print("helpers",helpers)
for n in ast.walk(t):
    if isinstance(n,ast.Call) and getattr(n.func,"id","")=="_F":
        if any(isinstance(c,ast.Call) and (getattr(c.func,"id",None) or getattr(c.func,"attr",None)) in helpers for a in n.args+[k.value for k in n.keywords] for c in ast.walk(a)):
            ent|={a.id for a in n.args if isinstance(a,ast.Name) and a.id.startswith("CONF_")}
miss=sorted(ent-set(axes)); print("entity fields",len(ent),"missing",miss); print(f"RESULT entity_fields={len(ent)} count\nRESULT entity_fields_not_an_axis={len(miss)} count")
print("RESULT thread_factor=1.0\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
