import json, pathlib, sys, types
C = pathlib.Path(sys.argv[1]) / "custom_components/heatpump_optimizer"
m = types.ModuleType("messages"); sys.modules["messages"] = m
exec(compile((C / "messages.py").read_text(), "messages.py", "exec"), m.__dict__)
D = {p.stem: json.loads(p.read_text()) for p in (C / "translations").glob("*.json")}
langs = sys.argv[2].split(",")
for k in sorted(D["en"]["issues"]):
    r = m.row_of(k)
    print(f"{r.urgency:7s}{r.group:10s}{k}")
    for l in langs:
        print(f"    {l}: {D[l]['issues'][k].get('title')}")
print("EVENT SENTENCES")
for k in sorted(k for k in D["en"]["exceptions"] if k.startswith("message_")):
    print(k)
    for l in langs:
        print(f"    {l}: {D[l]['exceptions'][k]['message']}")
