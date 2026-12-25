from split import *;import statistics as st,random,sys
FIX=['fcaf976167','0f2e930cbd','a68c4768dc','31b63d0796','954510d617']
def changed(h):
    old,new=card(h+'^1'),card(h);d=subprocess.run(['diff','-U0',old,new],capture_output=True,text=True).stdout
    a,b=set(),set()
    for m in re.finditer(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',d,re.M):
        o,on,n,nn=int(m[1]),int(m[2] or 1),int(m[3]),int(m[4] or 1);a|=set(range(o,o+on));b|=set(range(n,n+nn))
    return old,new,a,b
D=[changed(h) for h in FIX]
def names_hit(p,ls,o):
    s=segs(p,o);out=set()
    for l in ls:
        for f,t,m in s:
            if f<=l<=t: out.add(m);break
    return out
for cuts in('cuts_fine.txt','cuts_coarse.txt'):
    o,mods=owners(cuts);size={}
    for r in base:
        m=next((o[n] for n in r['names']),None) or 'register';size[m]=size.get(m,0)+r['to']-r['from']+1
    tot=sum(size.values());L=[];N=[];X=[]
    print('==',cuts,tot)
    for h,(old,new,a,b) in zip(FIX,D):
        hit=names_hit(old,a,o)|names_hit(new,b,o);l=sum(size[m] for m in hit);L.append(l);N.append(len(hit));X.append(l-(size['strings'] if 'strings' in hit else 0))
        print(h,len(a),len(b),'modules',len(hit),'lines',l,f'{l/tot:.1%}','without strings',X[-1],sorted(hit))
    print('MEDIAN modules',st.median(N),'lines',st.median(L),f'{st.median(L)/tot:.1%}','w/o strings',f'{st.median(X)/tot:.1%}')
    # null: same sizes, order shuffled
    random.seed(1);R1=[];R2=[]
    for _ in range(300):
        z=list(size.values());random.shuffle(z);bnd=[];c=0
        for v in z:c+=v;bnd.append((c,v))
        ls=[];ns=[]
        for _,new,a,b in D:
            scale=tot/sum(1 for _ in open(new));h={next(i for i,(e,_) in enumerate(bnd) if x*scale<=e+1) for x in b};ls.append(sum(bnd[i][1] for i in h));ns.append(len(h))
        R1.append(st.median(ls)/tot);R2.append(st.median(ns))
    R1.sort();R2.sort();print('NULL shuffled: lines median',f'{st.median(R1):.1%}','5%..95%',f'{R1[15]:.1%} {R1[284]:.1%}','modules',st.median(R2),R2[15],R2[284])
