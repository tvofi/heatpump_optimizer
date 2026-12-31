import pickle,glob
def L(p):
    d={}
    for f in glob.glob(p+"*.pkl"): d.update(pickle.load(open(f,"rb")))
    return d
import re
num=lambda s: float(re.sub(r"[^0-9eE.+-]","",s.replace("np.float64","")))
a,b=L("HOME/o/bu-base-"),L("HOME/o/bu-head-"); up=dn=eq=0; rows=[]
for i in sorted(a):
    x,y=(num(d[i]["got"]["objective_value"]) for d in(a,b))
    if x!=y: rows.append((round((y-x)/max(abs(x),1e-9)*100,3),i)); 
rows.sort(); print("objective differs",len(rows),"better at head",sum(r[0]<0 for r in rows),"worse",sum(r[0]>0 for r in rows)); print(rows[:4],rows[-8:])
sp=[(num(a[i]["got"]["work_spent"]),num(b[i]["got"]["work_spent"])) for i in a]; print("work spent mean",sum(s[0] for s in sp)/len(sp),sum(s[1] for s in sp)/len(sp))
