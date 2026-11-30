import json,sys
sys.path.insert(0,'dev/audit/harnesses'); sys.path.insert(0,'tools/policy')
import features_freeze as f, budget_raise_gate as b
src=open(f.FROZEN_SCRIPT).read(); mt=open(f.MANIFEST).read(); man=json.loads(mt)
print("features.py lines", src.count("\n"), "manifest lines", man["lines"])
plant=['R.section("planted freeze probe")\n','R.check("planted", True)\n']
app=src+''.join(plant)
re=json.dumps(dict(man,lines=app.count("\n"),spans=f.measure(app)["spans"]),indent=1)+"\n"
r=b.file_raises(f.MANIFEST,mt,re)
print("lines raise:", any(": lines:" in x for x in r), "spans raise:", any(": spans:" in x for x in r))
