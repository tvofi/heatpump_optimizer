import json,sys,glob
S,J,a,b=sys.argv[1:5]; r={}
for f in glob.glob(f'{S}.{J}.?.json'): r.update(json.load(open(f)))
bad={c:v.get('raised') for c,v in r.items() if 'raised' in v}; ok={c:v for c,v in r.items() if c not in bad}; n=len(ok)
d=lambda k:{c:v[b][k]-v[a][k] for c,v in ok.items()}
st,sc,un,bi=d('starts'),d('score'),d('under'),d('bill')
m=lambda x:sum(x.values())/n
print(f"{S} {a}->{b}: houses {n} raised {len(bad)} {list(bad.items())[:2]}; plans same {sum(v[a]['score']==v[b]['score'] for v in ok.values())}; notopt {[(c,v[b]['status']) for c,v in ok.items() if v[b]['status']!=v[a]['status']][:4]}")
print(f"  starts mean {sum(v[a]['starts'] for v in ok.values())/n:.2f}->{sum(v[b]['starts'] for v in ok.values())/n:.2f}; more {sum(x>0 for x in st.values())} fewer {sum(x<0 for x in st.values())} most +{max(st.values())}")
print(f"  score mean {m(sc):+.3f} worse>.08 {sum(x>.08 for x in sc.values())} worse>.5 {sum(x>.5 for x in sc.values())} worst {max(sc.values()):+.3f} best {min(sc.values()):+.2f}; better {sum(x<-.01 for x in sc.values())}")
print(f"  bill mean {m(bi):+.3f}; under mean {m(un):+.4f} worst {max(un.values()):+.3f}; rows {sum(v[b]['rows'] for v in ok.values())/sum(v[a]['rows'] for v in ok.values()):.3f}")
for c in sorted(ok,key=lambda c:-max(sc[c],st[c]*10,un[c]*3))[:int(sys.argv[5]) if len(sys.argv)>5 else 6]:
    x,y=ok[c][a],ok[c][b]; print("   ",c,' '.join(f"{k} {x[k]:.3f}->{y[k]:.3f}" for k in('starts','score','bill','under','minroom','hours_under')))
