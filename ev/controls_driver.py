import sys; sys.path[:0]=[sys.argv[1]+"/tests", sys.argv[1]+"/tests/hastub"]
import replay as R
res=R.controls()
red=[n for n,ok,_ in res if not ok]
print("RED", red, "cycle_cost:", sum(1 for n,_,_ in res if "cycle_cost" in n), "total", len(res))
for n,ok,d in res:
    if "cycle_cost" in n and n.split(":")[-1] in ("lane_prints_notice","supersession","runner_class_fallback"): print(n, ok, d[:400])
