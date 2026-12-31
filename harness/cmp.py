"""cmp.py WHOLE LANE...: check lines by exact text and count (numbers kept), and by the design's own rule."""
import re,sys,collections as C
rx=re.compile(r"^(?:[\d.]+\t)?\s+(ok|FAIL|SKIP)\s+(.*)$")
rd=lambda f:[(m[1],m[2].strip()) for m in map(rx.match,open(f,errors="replace")) if m]
end=lambda f:open(f,errors="replace").read().rstrip().split("\n")[-1]
n=lambda t:re.sub(r"\[.*","",re.sub(r"[-\d.]+","#",t)).strip()[:90]
w=C.Counter(rd(sys.argv[1])); L=[C.Counter(rd(f)) for f in sys.argv[2:]]
mx=C.Counter(); 
for l in L:
    for k,v in l.items(): mx[k]=max(mx[k],v)
def f(c): 
    r=C.Counter()
    for (o,t),v in c.items(): r[o,n(t)]+=v
    return r
W=f(w); M=C.Counter()
for l in L:
    for k,v in f(l).items(): M[k]=max(M[k],v)
print("whole",sum(w.values()),"checks,",len(W),"names after the design's shortening;", "sum over lanes",sum(sum(l.values()) for l in L))
miss=w-mx; dm=W-M; extra=[k for k in mx if k not in w]
print("missing by exact text",sum(miss.values()),"; by the design's rule",sum(dm.values()),"; lines in a lane that the whole lacks",len(extra),"; red only in a lane",sum(k[0]=="FAIL" for k in extra))
for k in list(miss)[:6]: print("   exact-missing",k[0],k[1][:170])
for k in [k for k in extra][:6]: print("   extra",k[0],k[1][:170])
for a in sys.argv[1:]: print("  ",a.split("/")[-1],end(a), open(a,errors="replace").readline().split("\t",1)[-1].strip()[:150] if a!=sys.argv[1] else "")
