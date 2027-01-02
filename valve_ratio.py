"""summer/1z/space/valve against its own budget, ten times: solve CPU over the reference solve as the sweep reads it."""
import sys,os,statistics as st
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress,inspect
c={c["label"]:{k:v for k,v in c.items() if k!="label"} for c in stress.sweep_combinations()}
print([n for n in dir(stress) if "eference" in n or "remeasure" in n])
lab="summer/1z/space/valve"; rec=stress.load_budget_table()[lab]["ratio"]
ref=getattr(stress,"reference_solve_ms",None) or getattr(stress,"reference_cpu_ms",None)
stress.build_case(**c[lab])
got=[(stress.build_case(**c[lab])["solve_cpu_ms"]) for _ in range(10)]
refs=[ref() for _ in range(10)] if ref else []
print(lab,"ms",[round(x,1) for x in got],"reference",[round(float(x if not isinstance(x,tuple) else x[0]),1) for x in refs],"recorded",rec,"load",os.getloadavg()[0])
