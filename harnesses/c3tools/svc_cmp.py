"""Compare services.yaml fields/required/default/selector ranges with the voluptuous schemas."""
import sys, yaml
import voluptuous as vol
sys.path.insert(0, "tests")
from heatpump_optimizer import services as S, config_flow as CF
Y = yaml.safe_load(open("custom_components/heatpump_optimizer/services.yaml"))
SCH = {n[len("SERVICE_SCHEMA_"):].lower(): getattr(S, n) for n in dir(S) if n.startswith("SERVICE_SCHEMA_")}
alias = {"set_thermal_parameters": "set_thermal_params", "restore_learned_snapshot": "restore_snapshot", "reset_heat_loss_learners": "reset_heat_loss"}
def inner(s):
    if isinstance(s, vol.All):
        for v in s.validators:
            if isinstance(v, vol.Schema): return v
    return s
def rng(v):
    if isinstance(v, vol.All):
        for x in v.validators:
            if isinstance(x, vol.Range): return (x.min, x.max)
    return None
def opts(v):
    if isinstance(v, vol.In): return list(v.container)
    if isinstance(v, list) and v and isinstance(v[0], vol.In): return list(v[0].container)
    return None
mism = []
for svc, spec in Y.items():
    sch = inner(SCH[alias.get(svc, svc)]).schema
    keys = {str(k): (k, v) for k, v in sch.items()}
    fields = (spec or {}).get("fields") or {}
    for f in set(keys) - set(fields): mism.append((svc, f, "in schema, not in yaml"))
    for f, fs in fields.items():
        if f not in keys: mism.append((svc, f, "in yaml, not in schema")); continue
        k, v = keys[f]
        req = isinstance(k, vol.Required)
        if fs.get("required", False) != req: mism.append((svc, f, f"required yaml={fs.get('required')} schema={req}"))
        d = getattr(k, "default", vol.UNDEFINED)
        dv = d() if callable(d) and d is not vol.UNDEFINED else d
        if "default" in fs and (dv is vol.UNDEFINED or dv != fs["default"]): mism.append((svc, f, f"default yaml={fs['default']} schema={dv}"))
        sel = fs.get("selector") or {}
        if "number" in sel:
            r = rng(v); ymin, ymax = sel["number"].get("min"), sel["number"].get("max")
            if r is None: mism.append((svc, f, f"selector {ymin}..{ymax}, schema no range"))
            elif (ymin, ymax) != tuple(r):
                kind = "WIDER(UI offers refused)" if (ymin < r[0] or ymax > r[1]) else "narrower"
                mism.append((svc, f, f"selector {ymin}..{ymax} vs schema {r[0]}..{r[1]} {kind}"))
        if "select" in sel:
            o = opts(v); yo = sel["select"]["options"]
            if o is None or sorted(map(str,o)) != sorted(map(str,yo)): mism.append((svc, f, f"select {yo} vs schema {o}"))
        ex = fs.get("example")
        if ex is not None:
            try: vol.Schema({k: v}, extra=vol.ALLOW_EXTRA)({f: ex} if True else {})
            except Exception as e: mism.append((svc, f, f"example {ex!r} refused: {e}"))
for m in mism: print("\t".join(map(str, m)))
print("MISMATCH=%d" % len(mism))
