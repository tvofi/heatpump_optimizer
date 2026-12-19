# exploratory: is the bare per-solve retained growth linear or saturating? (300 traced solves)
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v,"1")
import sys, gc, tracemalloc, collections
sys.argv=[sys.argv[0]]
for p in ("custom_components","tests/hastub","tests"): sys.path.insert(0,p)
import stress
c=next(x for x in stress.sweep_combinations() if x["label"]=="summer/1z/space")
spec={k:v for k,v in c.items() if k!="label"}
for _ in range(200): stress.build_case(**spec)
gc.collect()
tracemalloc.start(1)
for _ in range(10): stress.build_case(**spec); gc.collect()
s0=tracemalloc.take_snapshot()
cur=[]
N=300
for _ in range(N):
    stress.build_case(**spec); gc.collect(); cur.append(tracemalloc.get_traced_memory()[0])
s1=tracemalloc.take_snapshot()
def slope(ys):
    n=len(ys); mx=(n-1)/2; my=sum(ys)/n
    return sum((i-mx)*(y-my) for i,y in enumerate(ys))/sum((i-mx)**2 for i in range(n))
for a,b in ((0,60),(60,120),(120,180),(180,240),(240,300),(0,300)):
    print(f"window {a}-{b}: slope {slope(cur[a:b]):.1f} B/solve, growth {cur[b-1]-cur[a]}")
flt=[tracemalloc.Filter(False, tracemalloc.__file__)]
st=s1.filter_traces(flt).compare_to(s0.filter_traces(flt),"lineno")
print("TOTAL", sum(x.size_diff for x in st))
for x in st[:12]: print(x)
