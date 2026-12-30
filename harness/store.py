"""usage: store.py <tree>  does the debug store keep a row that carries the work counters across a restart?"""
import sys,json; T=sys.argv[1]; sys.path[:0]=[T+"/tests/hastub",T+"/custom_components",T]
from heatpump_optimizer import store_schema as SS, debugger as D
b={"t":"2026-01-15T00:00:00+00:00","mode":"auto","solve_wall_ms":12.0}
X=[("no counters",{}),("budget",{"work_budget":18750.0}),("spent",{"work_spent":14200.0}),("dropped 1 key",{"work_dropped":{"starts":3}}),("dropped 2 keys",{"work_dropped":{"starts":3,"evaluations":1}}),("dropped empty",{"work_dropped":{}})]
for n,x in X:
    row={**b,**x}; kept=D._kept(json.loads(json.dumps({"rows":[row]})),"rows",frozenset({"t"}))
    print("STORE",n,"| admitted",SS.admitted("debug",{"rows":[row]}),"| rows kept on load",len(kept),"of 1")
