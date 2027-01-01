"""Feasibility only, not a proposal of code: while the stop memory bars the step under the water, the run keeps its last sent value instead of following the water up."""
import sys
import bar as B
PA=B.PA; O=PA._on_asked_side
def keep(held,rec,inp,now,level,hi):
    out=O(held,rec,inp,now,level,hi)
    last=getattr(rec,"_last",None)
    if out is not None and last is not None and rec.w_c<level<=out: out=min(out,max(last,PA._bounded(inp,"space_setpoint",rec.w_c-1.5,lo=rec.w_c-1.5,hi=hi)))
    rec._last=out
    return out
PA._on_asked_side=keep
if __name__=="__main__":
  from concurrent.futures import ProcessPoolExecutor
  V={k:v for k,v in B.V.items() if "NOBAR" not in k and "stop_k=4" not in k}
  with ProcessPoolExecutor(2) as ex:
    for k,r,g in ex.map(B.f,V.items()): print("LEAD",k,"| kWh/3h",r['kwh'],"starts",r['starts'],"setmax",r['set_max'])
