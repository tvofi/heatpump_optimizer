"""Reviewer's A/A null control and planted 10% solve slowdown, through the PR's own capture_work_rows and sweep_budget_verdict. Serial on an idle box."""
import os,sys,json
H=os.path.expanduser("~"); os.chdir(H+"/aa"); sys.path[:0]=[H+"/aa/tests",H+"/aa/tests/hastub",H+"/aa/custom_components"]
import stress
p=H+"/slow/tests/stress.py"; s=open(p).read()
i=s.index("def build_case("); 
import re
m=re.search(r"\n( +)(\w+) = \(?\s*\(?time\.process_time\(\) - (\w+)\)? \* 1000",s[i:]) or re.search(r"\n( +)(\S+) = .*time\.process_time\(\) - (\w+)",s[i:])
print("plant before:",m.group(0).strip(),flush=True); ind,t0=m.group(1),m.group(3)
at=i+m.start()
s=s[:at]+f"\n{ind}_p_now = time.process_time(); _p_end = _p_now + 0.10 * (_p_now - {t0})\n{ind}while time.process_time() < _p_end: pass"+s[at:]
open(p,"w").write(s)
R={}
for n,d in (("A1","aa"),("A2","aa"),("SLOW10","slow"),("A3","aa")):
    rows,note=stress.capture_work_rows(H+"/"+d,f"{H}/ev/rows_{n}.json"); R[n]=rows
    print(n,note,round(sum(r["solve_cpu_ms"] for r in rows.values())/1000,2) if rows else "",flush=True)
print("head 4be447b997eb4ed15da2a274957a7c49b31ef61d factor",stress.SWEEP_BASE_FACTOR)
for h,b in (("A2","A1"),("A3","A1"),("A3","A2"),("SLOW10","A1"),("SLOW10","A2"),("SLOW10","A3")):
    ok,summ,_=stress.sweep_budget_verdict(60.0,{k:v["solve_cpu_ms"] for k,v in R[h].items()},R[b]); print("RESULT",h,"vs",b,"ok" if ok else "FAIL",summ[:110])
