import sys,os; os.environ.update(STEP="15",SCAN="1"); sys.argv=['m','judge','~/w/sr','x','0','1']
exec(open('~/p/mine15.py').read().split('if __name__')[0])
from heatpump_optimizer import runs as R
src=json.load(open('JS.in.json')); cs={c[0]:c for c in cases()}
for c in ('k4 winter_cold w60|1z|-','k5 winter_cold w60|1z|-','k7 winter_cold w60|1z|-','k5 winter_cold w60|1z|dhw','k10 winter_cold w60|1z|dhw'):
    _,two,dhw,cfg,giv=cs[c]; f=plan(two,dhw,{**cfg,'cycling_cost':0.5},giv)
    v={'base':src[c]['scan.v12'],'head':src[c]['scan.sr'],'few':f}; j=judge(two,dhw,cfg,giv,v)
    e=lambda q:R.edge_count(np.array(q['p'])+(np.array(q['d']) if q['d'] else 0))
    print(c,' | '.join(f"{n} starts {e(v[s])} score {j[s]['score']:.1f} bill {j[s]['bill']:.1f} under {j[s]['under']:.2f}" for n,s in(('v12','base'),('head','head'),('head, start price 0.5','few'))),flush=True)
