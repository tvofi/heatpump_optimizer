"""What a full solve's pace asks of a shortened one that runs its starts in turn: pace.py <tree> <r>, r = seconds a unit in turn over side by side."""
import sys; tree,r=sys.argv[1],float(sys.argv[2]); sys.path[:0]=[tree+"/tests/hastub",tree+"/custom_components"]
from heatpump_optimizer import work as w
for need in (400000.,800000.):
    for full_s in (600,900,1200,1500,1750):
        p=w.after_solve(w.Pace(),None,need,full_s); k=w.after_timeout(p,None); b=w.budget(k,15,"")
        took=b/p.speed*r; line=f"need {need:.0f}, full solve {full_s} s; one kill; next budget {b:.0f} takes {took:.0f} s{' KILLED' if took>w.DEADLINE_S else ''}"
        if took<=w.DEADLINE_S:
            n=w.after_solve(k,b,b,took); line+=f"; then a full solve is {'tried at once' if w.budget(n,15,'') is None else 'held back '+str(w._retry_after(n,15))+' plans'}"
        print(line)
