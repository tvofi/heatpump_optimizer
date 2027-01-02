"""Attack the split of the self-tests: run as halves_attack.py <tree>."""
import sys, random, json, copy, math
from pathlib import Path
root=Path(sys.argv[1]); sys.path.insert(0,str(root/"tools/ci"))
import selftest_scope as st
steps=st.workflow_steps(root); every=st.gated_ids(steps); table=st.load_table(root/st.TABLE)
print("gated",len(every),"timed",sum("seconds" in e for e in table["steps"].values()))
def ok(v,tab):
    a,b=st.halves(v,steps,tab)
    if b=="none": return a==v
    want=every if v=="all" else v.split()
    return sorted(a.split()+b.split())==sorted(set(want))
rnd=random.Random(1); bad=0; split=0
odd=[float("nan"),float("inf"),-5,0,1e300,1,900,5000]
for k in range(3000):
    sel=rnd.sample(every,rnd.randint(1,len(every))); v=" ".join(sel)
    t={"steps":{i:({"seconds":rnd.choice(odd)} if rnd.random()<.8 else {}) for i in every}}
    for tab in (table,t):
        if not ok(v,tab): bad+=1
        split+=st.halves(v,steps,tab)[1]!="none"
print("random selections x2 tables: 6000, lost or doubled",bad,"split",split)
for v in ("","all","none"," ".join(every[:3]+["nosuch"])): print(repr(v[:30]),[x[:40] for x in st.halves(v,steps,table)])
old=copy.deepcopy(table)
for e in old["steps"].values(): e.pop("seconds",None)
print("branch cut before the merge (table without seconds):",[x[:20] for x in st.halves("all",steps,old)])
a,b=st.halves("all",steps,table); T=lambda s:round(sum(table["steps"][i].get("seconds",0) for i in s.split())/60)
print("full set, traced minutes",T(a),T(b))
