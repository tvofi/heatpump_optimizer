"""What the rows added since a base cost in solve CPU, beside their recorded ratios."""
import sys,os,json,subprocess,tempfile
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
base=sys.argv[1]; t=stress.load_budget_table()
def old(r): return set(json.loads(subprocess.check_output(["git","show",f"{r}:tests/stress_budgets.json"])))
new=[l for l in t if l not in old(base)]; back=[l for l in t if l not in old("61c318de150")]
import time
ref=[stress.reference_solve() for _ in range(5)]; print("reference",[x if not isinstance(x,tuple) else x[0] for x in ref][:5] if not isinstance(ref[0],dict) else ref[0].keys())
here,why=stress.capture_work_rows(os.getcwd(),os.path.join(tempfile.gettempdir(),"here.json"),None); print(why)
ms=lambda ls:sum(here[l]["solve_cpu_ms"] for l in ls)/1e3
for name,ls in (("all",list(t)),("new since the base",new),("back since 61c318de150",back)):
    print(name,len(ls),"recorded",round(sum(t[l]["ratio"] for l in ls),1),"CPU s here",round(ms(ls),1))
