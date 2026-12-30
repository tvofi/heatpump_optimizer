import json,glob,sys
H=__import__('os').path.expanduser('~/w/out/')
def rd(e,t):
    r={}
    for f in glob.glob(f"{H}hot{e}_{t}.*"):
        if f.endswith('err'): continue
        for x in open(f):
            if x[:1]=='{': y=json.loads(x); r[y['i']]=y
    return r
R=[]
for e in (0,1,2):
    d={t:rd(e,t) for t in ('cum','v5','b4','main')}; c=d['cum']
    for t in ('v5','main','b4'):
        o=d[t]; ok=[i for i in c if i in o and 'err' not in c[i] and 'err' not in o[i]]
        if not ok: continue
        S=lambda r,k:sum(r[i][k] for i in ok)
        print(f"seed {e} fix against {t}: {len(ok)} houses, errors {sum('err' in c[i] for i in c)}/{sum('err' in o[i] for i in o)}, moved {sum(c[i]['dig']!=o[i]['dig'] for i in ok)}; missed K sum {S(o,'miss'):.2f} > {S(c,'miss'):.2f}, worst house {max(o[i]['miss'] for i in ok):.2f} > {max(c[i]['miss'] for i in ok):.2f}; money {S(o,'cost'):.2f} > {S(c,'cost'):.2f}; steps {S(c,'steps')/S(o,'steps'):.4f}x")
        eq=[i for i in ok if abs(c[i]['miss']-o[i]['miss'])<=.05]; print(f"   equal hot water ({len(eq)} houses): money {sum(o[i]['cost'] for i in eq):.2f} > {sum(c[i]['cost'] for i in eq):.2f}, objective {sum(o[i]['obj'] for i in eq):.2f} > {sum(c[i]['obj'] for i in eq):.2f}")
        for i in ok:
            x,y=o[i],c[i]
            if y['miss']>x['miss']+.1: print(f"   MISSES MORE house {i}: missed {x['miss']:.2f}>{y['miss']:.2f} cost {x['cost']:.2f}>{y['cost']:.2f} obj {x['obj']:.2f}>{y['obj']:.2f} | {y['house']}")
            elif t=='b4' and x['dig']!=y['dig']: print(f"   moved house {i}: missed {x['miss']:.2f}>{y['miss']:.2f} cost {x['cost']:.2f}>{y['cost']:.2f} breach {x['breach']:.0f}>{y['breach']:.0f} | {y['house']}")
