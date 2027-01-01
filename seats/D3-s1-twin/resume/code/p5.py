import json
W="@ROOT@/work/"
b=[json.loads(l) for l in open(W+"base.jsonl")]
for s in ("entities","features_actuation","features_model","features_surface","features_dhw","finite_boundary"):
    c=json.load(open(W+"ctrace/%s.json"%s)); x=[r for r in b if r["script"]=="tests/%s.py"%s]
    if not x: print(s,"no base"); continue
    x=x[-1]; print(s,"base",len(x["fails"]),x["failed"],x["rc"],"trace",len(c["fails"]),c["failed"],c["rc"], "only trace",[f[:90] for f in c["fails"] if f not in x["fails"]][:8],"only base",[f[:60] for f in x["fails"] if f not in c["fails"]][:5])
