import pickle,sys
a,b={},{}
for k in sys.argv[3:]: a.update(pickle.load(open(sys.argv[1]+k+".pkl","rb"))); b.update(pickle.load(open(sys.argv[2]+k+".pkl","rb")))
assert a.keys()==b.keys(); bad=0; vals=0
for n in a:
    for x,y in zip(a[n][0],b[n][0],strict=True):
        vals+=len(x); d=[f for f in x if x[f]!=y.get(f)]
        if d or x.keys()!=y.keys(): bad+=1; print("DIFF",n,d)
    if a[n][1]!=b[n][1]: bad+=1; print("LOG",n,a[n][1],b[n][1])
print("RESULT scenarios=%d fields=%d logs=%d differing=%d cpu_a=%.1f cpu_b=%.1f"%(len(a),vals,sum(len(v[1]) for v in a.values()),bad,sum(v[2] for v in a.values()),sum(v[2] for v in b.values())))
