set -e; cd "$1"; Q=$2; git checkout -q .; rm -f custom_components/heatpump_optimizer/thermal_learning.py
python3 $Q/move.py . $Q/head.txt ${TMPDIR:-/tmp}/riders.txt; python3 $Q/finish.py . ${TMPDIR:-/tmp}/riders.txt; python3 $Q/hdr.py .
python3 $Q/writes.py .
python3 $Q/prune.py .
python3 - <<'X'
import ast,builtins,re
for f in("coordinator","thermal_learning"):
    s=open(f"custom_components/heatpump_optimizer/{f}.py").read();t=ast.parse(s)
    bound=set(dir(builtins))|{"__file__"}
    for n in ast.walk(t):
        if isinstance(n,(ast.Import,ast.ImportFrom)):bound|={(a.asname or a.name.split(".")[0]) for a in n.names}
        elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):bound.add(n.name)
        elif isinstance(n,ast.arg):bound.add(n.arg)
        elif isinstance(n,ast.Name) and not isinstance(n.ctx,ast.Load):bound.add(n.id)
        elif isinstance(n,ast.ExceptHandler) and n.name:bound.add(n.name)
    print(f,"UNDEF",sorted({n.id for n in ast.walk(t) if isinstance(n,ast.Name) and n.id not in bound}))
    words={}
    for w in re.findall(r"\w+",re.sub(r'"""(.|\n)*?"""','',s)):words[w]=words.get(w,0)+1
    print("  UNUSED",[a.asname or a.name for n in t.body if isinstance(n,(ast.Import,ast.ImportFrom)) for a in n.names if words.get((a.asname or a.name).split(".")[0],0)<2 and a.name!="annotations"])
X
python3 - <<'X'
import json,re,ast
p="tests/seam_map.json";d=json.load(open(p));s=d["seams"]
t=ast.parse(open("custom_components/heatpump_optimizer/coordinator.py").read())
top={"coordinator."+n.name for n in t.body if hasattr(n,"name")};m={x.name for n in t.body if isinstance(n,ast.ClassDef) and n.name=="HeatPumpOptimizerCoordinator" for x in n.body if hasattr(x,"name")}
d["seams"]={k:v for k,v in s.items() if k in top or k in m}
d["seams"].update({"_init_learned":"core","_event_memory":"core","_load_event_memory":"core","_note_cop_watch":"core"})
json.dump(d,open(p,"w"),indent=2,ensure_ascii=False);open(p,"a").write("\n")
X
