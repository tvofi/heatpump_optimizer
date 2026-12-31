"""cmp2.py NAME SEEDS...: the fix's houses against v11.3.5, main and 948da55b12 (out/NAME<seed>_<tree>.*). An own tank's miss is each tree's own reading.
A layered store has no model in v11.3.5 or main, so their plans are played on the fix's model (r_v5, r_main) and compared with the fix's plan played so too."""
import json,glob,sys,os
H=os.path.expanduser('~/w/out/')
def rd(n,t):
    r={}
    for f in glob.glob(f"{H}{n}_{t}.[0-9][0-9]"):
        for x in open(f):
            if x[:1]=='{': y=json.loads(x); r[y['i']]=y
    return r
for e in sys.argv[2:]:
    n=sys.argv[1]+e; c,b=rd(n,'cum'),rd(n,'b4'); bad=[i for i in c if 'err' in c[i]]
    print(f"== {n}: {len(c)} houses, errors {[(i,c[i]['err'][:80]) for i in bad]}; calls of the rule that differ from the old rule: {sum(d.get('differ',0) for d in c.values())} in houses {[i for i in c if c[i].get('differ')]}")
    if b:
        mv=[i for i in c if i in b and 'err' not in c[i] and 'err' not in b[i] and c[i]['dig']!=b[i]['dig']]; print(f"  against 948da55b12: {len(set(c)&set(b))} houses, moved {mv}")
        for i in mv: print(f"    {i}: missed {b[i]['miss']:.2f} > {c[i]['miss']:.2f}, cost {b[i]['cost']:.2f} > {c[i]['cost']:.2f}, steps x{c[i]['steps']/b[i]['steps']:.2f} | {c[i]['house']}")
        s=[i for i in c if i in b and 'err' not in c[i] and 'err' not in b[i]]; print(f"    all: missed {sum(b[i]['miss'] for i in s):.2f} > {sum(c[i]['miss'] for i in s):.2f}, steps x{sum(c[i]['steps'] for i in s)/sum(b[i]['steps'] for i in s):.4f}")
    for t in ('v5','main'):
        o=rd(n,t)
        for kind,pick in (('own tank',lambda h:', tank,' in h),('layered store, played on the same model',lambda h:'layered' in h)):
            P=[]; skip=0
            for i,d in c.items():
                if 'err' in d or i not in o or 'err' in o[i] or not pick(d['house']): continue
                if kind=='own tank': x,y=o[i],d
                else:
                    x,y=d.get('r_'+t),d.get('r_self')
                    if not x or not y or 'err' in x or 'err' in y: skip+=1; continue
                P.append((i,x,y,d['house']))
            if not P: print(f"  against {t}, {kind}: none ({skip} not played)"); continue
            S=lambda k,j:sum(p[j][k] for p in P); eq=[p for p in P if abs(p[1]['miss']-p[2]['miss'])<=.05]
            print(f"  against {t}, {kind}: {len(P)} houses ({skip} not played): missed {S('miss',1):.2f} > {S('miss',2):.2f}, worst {max(p[1]['miss'] for p in P):.2f} > {max(p[2]['miss'] for p in P):.2f}; equal hot water {len(eq)}: money {sum(p[1]['cost'] for p in eq):.2f} > {sum(p[2]['cost'] for p in eq):.2f}, objective {sum(p[1]['obj'] for p in eq):.2f} > {sum(p[2]['obj'] for p in eq):.2f}")
            for i,x,y,h in P:
                if y['miss']>x['miss']+.1: print(f"    MISSES MORE {i}: {x['miss']:.2f} > {y['miss']:.2f}, cost {x['cost']:.2f} > {y['cost']:.2f}, rule differs {c[i].get('differ')} | {h}")
