import sys,re,ast,pathlib
src=open(sys.argv[1]).read();lines=src.splitlines();pkg=pathlib.Path("custom_components/heatpump_optimizer")
a=int(bool(re.search(r"__init__\.py's\s*#?\s*``_positive\(\)``",src)) and "def _positive(" not in (pkg/"__init__.py").read_text())
i=next((k for k,l in enumerate(lines) if "R10-WATER-SETPOINT-FEEDBACK" in l and l.lstrip().startswith("#")),None)
b=0
if i is not None:
    j=i
    while lines[j].lstrip().startswith("#"): j+=1
    b=int("POWER_FEEDBACK" not in lines[j])
m=re.search(r"Heat Pump Action publishes .*?(?=\nHEAT_PUMP_ACTION_STATES)",src,re.S);block=m.group(0) if m else ""
named=set(re.findall(r"[A-Za-z_][\w.]*",block))
prod=set()
for p in pkg.glob("*.py"):
    if p.name in ("const.py","heat_curve.py"): continue
    for fn in ast.walk(ast.parse(p.read_text())):
        if not isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef)): continue
        for n in ast.walk(fn):
            if (isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str) and any(isinstance(x,ast.Subscript) and isinstance(x.slice,ast.Constant) and x.slice.value=="mode" for x in n.targets)) or (isinstance(n,ast.Dict) and any(isinstance(k,ast.Constant) and k.value=="mode" and isinstance(v,ast.Constant) and isinstance(v.value,str) for k,v in zip(n.keys,n.values))):
                prod.add((p.stem,fn.name))
c=int(bool(block) and any(f"{s}.{f}" not in named and f not in named for s,f in prod if f!="_fixed_mode_action"))
print([ (s,f) for s,f in prod if f"{s}.{f}" not in named and f not in named],file=sys.stderr);print(a+b+c)
