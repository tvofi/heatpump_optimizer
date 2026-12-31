import re,glob,collections as C,os,sys
S=os.environ["S"]; rx=re.compile(r"^(?:[\d.]+\t)?\s+(ok|FAIL|SKIP)\s+(.*)$")
rd=lambda f:C.Counter((m[1],m[2].strip()) for m in map(rx.match,open(f,errors="replace")) if m)
rc=lambda f:open(f,errors="replace").read().rstrip().split("END rc=")[-1]
short=lambda t:re.sub(r"[-\d.]+","#",t.split("[")[0])[:90]
tot=C.Counter()
for i in range(10):
    for s in("features_surface","features_inputs"):
        w=f"{S}/f{i}/{s}.txt"; L=[f"{S}/f{i}/{s}-{k}.txt" for k in(1,2,3,4)]
        a=rd(w); b=C.Counter()
        for l in L:
            for k,v in rd(l).items(): b[k]=max(b[k],v)
        fa={short(t) for o,t in a if o=="FAIL"}; fb={short(t) for o,t in b if o=="FAIL"}
        red=rc(w)!="0"; lred=any(rc(l)!="0" for l in L); tot[red,lred]+=1
        print(i,s,"whole rc",rc(w),"checks",sum(a.values()),"FAIL",len(fa),"| lanes rc",[rc(l) for l in L],"checks",sum(b.values()),"FAIL",len(fb),"| FAIL names only whole",len(fa-fb),"only lanes",len(fb-fa), "| ok in the whole, absent in the lanes",sum(((C.Counter({k:v for k,v in a.items() if k[0]=="ok"}))-b).values()))
        for t in list(fa-fb)[:3]: print("      not red in the lanes:",t)
print("(whole red, lanes red):",dict(tot))
