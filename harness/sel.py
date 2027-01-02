import sys,json,contextlib,io
sys.path.insert(0,sys.argv[1]+"/tests"); sys.path.insert(0,sys.argv[1]+"/tests/hastub")
import os; os.chdir(sys.argv[1]); import closure as c
for why,f in dict(product=["custom_components/heatpump_optimizer/coordinator.py"],test=["tests/features_plan.py"],deleted=["custom_components/heatpump_optimizer/nosuch_now.py"],renamed=["tests/harness.py","tests/harness_new.py"],unnamed=["tools/zz_unknown.bin"],doc=["README.md"]).items():
    with contextlib.redirect_stdout(io.StringIO()): r=c.select(f)
    print(why,json.dumps({k:(v if not isinstance(v,(list,dict)) else len(v)) for k,v in r.items()},default=str)[:220])
