"""The budget after one kill, before and after the design: pace.py <tree> <r> [units of a full solve] [its seconds ...]. r = seconds a unit takes in turn over side by side (1 = before the design).
The machine's last full solve took `full` seconds and `need` units; the next one is killed at the deadline."""
import sys; tree,r=sys.argv[1],float(sys.argv[2]); sys.path[:0]=[tree+"/tests/hastub",tree+"/custom_components"]
from heatpump_optimizer import work as w
need=float(sys.argv[3]) if len(sys.argv)>3 else 400000.
for full in map(float,sys.argv[4:] or (900,1200,1700,2400)):
    speed=need/full  # side by side
    if full>w.DEADLINE_S:  # a full solve never lands: only shortened ones are measured, and their own speed is the one in turn
        k,note=w.after_timeout(w.Pace(),None),"full solve never lands"
    else: k,note=w.after_timeout(w.after_solve(w.Pace(),None,need,full),None),"one kill"
    kills=1; log=[]
    for _ in range(4):
        b=w.budget(k,15.,"")
        if b is None: log.append("full solve"); break
        took=b/speed*r
        if took>w.DEADLINE_S: log.append(f"{b:.0f} units: {took:.0f} s, KILLED"); k=w.after_timeout(k,b); continue
        log.append(f"{b:.0f} units: {took:.0f} s"); k=w.after_solve(k,b,b,took)
        n=w.budget(k,15.,""); log.append("full solve next" if n is None else f"{w._retry_after(k,15.)} shortened plans before the next full solve"); break
    print(f"r {r:.2f} full {full} s ({note}): "+"; ".join(log))
