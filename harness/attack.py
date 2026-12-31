import sys; sys.argv=["d","--none"]; src=open("SCRATCH/d/harness/divide.py").read().split('if __name__')[0]; exec(src)
def show(n,f): print(("CAUGHT " if f else "SILENT ")+n+": "+str(f[:2]))
B=[f"a.py::{i}" for i in range(6)]
T={b:[60.]*5 for b in B}; d=divide(B,T,n=3); R=[(k,3,v) for k,v in d.items()]
show("null control",once(B,R))
# a block that ended early with rc 0 still writes its name: the receipt has no field for the checks it printed
show("a block that stops after 1 of 40 checks, rc 0, receipt written",once(B,R))
show("two sections with one title, both run",once(B+["a.py::0"],[(k,3,v) for k,v in divide(B+["a.py::0"],T,n=3).items()]))
show("two sections with one title, one of them left out",once(B+["a.py::0"],R))
show("a receipt of another commit's tree with the same block names",once(B,R))
show("no block listed and no shard started",once([],[]))
show("no shard started",once(B,[]))
show("an empty shard, all blocks elsewhere",once(B,[(1,2,B),(2,2,[])]))
# prices
for n,t in(("empty table",{}),("zero seconds",{b:[0.]*5 for b in B}),("NaN",{**T,"a.py::0":[float("nan")]*5}),("negative",{**T,"a.py::0":[-900.]*5}),("text",{**T,"a.py::0":["x"]*5})):
    try: x=divide(B,t); print("PLAN  ",n,{k:len(v) for k,v in x.items()},once(B,[(k,len(x),v) for k,v in x.items()]) or "every block once")
    except Exception as e: print("RAISES",n,type(e).__name__,e)
# growth by ten minutes: longest shard after g main runs with the new time
B=[f"s{i}.py" for i in range(30)]; import random; random.seed(1); base={b:random.choice([30,60,120,240,400]) for b in B}
now=dict(base); now["s3.py"]+=600; best=max(sum(now[b] for b in v) for v in divide(B,{b:[now[b]] for b in B},n=3).values())
print("total before %d s, after %d s; best longest shard %d s"%(sum(base.values()),sum(now.values()),best))
for g in range(6):
    t={b:[base[b]]*5 for b in B}; t["s3.py"]=[base["s3.py"]]*5+[now["s3.py"]]*g
    x=divide(B,t,n=3); print("  after",g,"main runs with it: longest shard",max(sum(now[b] for b in v) for v in x.values()),"s, planned shard count",len(divide(B,t)))
t={b:[base[b]]*5 for b in B}; now["new.py"]=600; x=divide(B+["new.py"],t,n=3); print("a new ten-minute script: priced",price(B+["new.py"],t)["new.py"],"s; longest shard",max(sum((now if b=="new.py" else base)[b] for b in v) for v in x.values()),"best",max(sum((now if b=="new.py" else base)[b] for b in v) for v in divide(B+["new.py"],{**t,"new.py":[600]},n=3).values()))
