exec(open('BOX/rv/r3.py').read().split("for lab,sc,c in")[0]); SC.update({E:.58}); CUT.clear()
import statistics as S
st=[];ent=[];new=[];n2=0
for m,J in rows:
    d=T.get(m[0],{}); c=d.get('closures') or {}
    if len(c)<2: continue
    a=mk(c,1,3,())[0]; b=mk(c,2,3,())[0]; n2+=a-b>180
    st.append((180 if a-b>180 else 0)+90)            # one more start where a second shard is drawn, and the closing job
    ent.append(sum((d.get(k) or {}).get(E,0)*.42 for k in('closures','coverage'))); new.append(b)
print(f'{len(st)} runs that record; a second shard drawn in {n2}; added runner minutes per run median {S.median(st)/60:.1f} max {max(st)/60:.1f}; entities.py saved in closures+coverage median {S.median(ent)/60:.1f}; net {S.median([x-y for x,y in zip(st,ent)])/60:.1f}; worse in {sum(x>y for x,y in zip(st,ent))}')
r=med(lambda m,J:arm(m,J,4,1,0,())); g=[i for i,(m,J) in enumerate(rows) if J['gate'][2]=='success']
rnd=random.Random(1); bs=sorted(100*(1-S.median([r[i] for i in ix])/S.median([B[i] for i in ix])) for ix in([rnd.randrange(30) for _ in r] for _ in range(2000)))
q=lambda v:(round(S.quantiles(v,n=4)[0],1),round(S.quantiles(v,n=4)[2],1))
print(f'median before {S.median(B):.1f} quartiles {q(B)}; after {S.median(r):.1f} quartiles {q(r)}; saving {100*(1-S.median(r)/S.median(B)):.1f} % [{bs[50]:.1f}..{bs[1949]:.1f}]; later than today {sum(x>y+.5 for x,y in zip(r,B))}; green-gate {len(g)} runs {S.median([B[i] for i in g]):.1f} -> {S.median([r[i] for i in g]):.1f}')
