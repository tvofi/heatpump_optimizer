"""usage: store_e2e.py <tree>  the product's own meter, gate and row writer, then the debug store's own load"""
import sys,json; T=sys.argv[1]; sys.path[:0]=[T+"/tests/hastub",T+"/custom_components",T]
from types import SimpleNamespace as N; from datetime import datetime,timezone
from heatpump_optimizer import debugger as D, solve_gate as G
class C: accuracy=N(samples=[]); solve_failures=0; price_rows=96; integration_version="x"
kept={}
for name,drop in (("full plan",{}),("shortened plan",{"starts":3})):
    c=C(); G.solve_finished(G.gate_for(c),N(work_budget=18750.0,work_spent=14200.0,work_dropped=drop,solve_time_ms=12000.0))
    rows=[D.cycle_row(c,{"mode":"auto","solve_time_ms":12000.0},datetime(2026,1,15,h,tzinfo=timezone.utc),12000.0) for h in range(24)]
    print("RESULT",name,"rows written",len(rows),"rows kept after a restart",len(D._kept(json.loads(json.dumps({"rows":rows})),"rows",frozenset({"t"}))))
