import sys, yaml
sys.path.insert(0,"tests")
from heatpump_optimizer import const as C
Y = yaml.safe_load(open("custom_components/heatpump_optimizer/services.yaml"))
out=0
for svc, spec in Y.items():
    for f, fs in ((spec or {}).get("fields") or {}).items():
        n = (fs.get("selector") or {}).get("number")
        if not n: continue
        for name in ("DEFAULT_"+f.upper(),):
            d = getattr(C, name, None)
            if isinstance(d,(int,float)) and not isinstance(d,bool):
                ok = n["min"] <= d <= n["max"]
                if not ok: out+=1
                print(svc, f, d, n["min"], n["max"], "OK" if ok else "OUT")
print("OUT=%d"%out)
