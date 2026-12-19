import ast,re
src=open("custom_components/heatpump_optimizer/services.py").read()
c=open("custom_components/heatpump_optimizer/services.py").read()
names={n.id if isinstance(n,ast.Name) else None for call in ast.walk(ast.parse(src)) if isinstance(call,ast.Call) and getattr(call.func,'id','')=='async_register_admin_service' for n in [call.args[2]]}
import heatpump_optimizer.const as C
admin={getattr(C,n) for n in names}
y=open("custom_components/heatpump_optimizer/services.yaml").read()
m=re.search(r"# Admin-only.*?\n((?:#.*\n)+)",y)
listed=set(re.findall(r"\b([a-z_]+_[a-z_]+)\b",m.group(1).split(":",1)[1] if ':' in m.group(1) else m.group(1)))
miss=sorted(admin-listed); print("admin not in comment:",miss); print("MISMATCH=%d"%len(miss))
