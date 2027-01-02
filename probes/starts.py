import sys; sys.argv=['mine.py','judge','~/w/sr','x','0','1']
exec(open('~/p/mine.py').read().split('if __name__')[0])
from heatpump_optimizer import runs as R
d=json.load(open('~/p/J.in.json')); cs={c[0]:c for c in cases()}
pick=[c for c in cs if c.split('|')[0] in('month3h','month5h','zeroprice','flatprice','days2','day1','flat_nopeak','neg_nopeak','gains','solar','extreme','window15','floorup_nopeak','nightfree')]
for c in pick:
    v=d[c]; out=[]
    opt=build(*cs[c][1:])[0]
    for s in('v12','base','sr'):
        t=np.array(v[s]['p'])+(np.array(v[s]['d']) if v[s]['d'] else 0)
        out.append(f"{s} edges {R.edge_count(t):2d} price-count {R.start_count(t,opt.model.params.min_electrical_power):5.1f}")
    p=np.array(v['sr']['p']); q=p.reshape(-1,2).mean(1).repeat(2) if not v['sr']['d'] else p
    j=judge(*cs[c][1:],{'base':v['sr'],'flat':{**v['sr'],'p':list(q)}})
    print(f"{c:22s}",' | '.join(out),'| head score %.3f, hours levelled %.3f'%(j['base']['score'],j['flat']['score']) if not v['sr']['d'] else '')
