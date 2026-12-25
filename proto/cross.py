"""Every day type of extra.json on one admitted install of every class (layout, zones, store, wood), on two days. cross.py TREE DIR OUT.
The stored crossed.json was built with the refusals of the second round, and holds the default house as well."""
import os,sys,json
TREE,D,OUT=map(os.path.abspath,sys.argv[1:4]); HERE=os.path.dirname(os.path.abspath(__file__)); D+='/'; os.chdir(TREE); sys.argv=['x','none',TREE]
exec(open(D+'solve.py').read().split("#: The walks made since")[0]); exec(open(HERE+'/refusal.py').read())
adds={}
for k,n,w in json.load(open(D+'extra.json')): adds[n.split(', ')[-1]]=w['add']
cls={}
for k,n,w in json.load(open(D+'rows.json')):
    if k!='install' or why_not(k,n,w): continue
    p=problem(k,w)[0]
    if p.topology_layout=='two_tank_4way': continue
    cls.setdefault((p.topology_layout,p.two_zone_enabled,bool(p.buffer_is_store),bool(p.wood_tank_configured or w['config'].get('wood_furnace_enabled'))),(n,w))
R=[]
for c,(n,w) in cls.items():
    print(c,n)
    for a,add in adds.items():
        for pr,cl in (('winter_typical','winter_cold'),('shoulder','shoulder')):
            v={**w,'price':pr,'climate':cl,'add':add}
            y=why_not('x',n,v)
            if not y: R.append(['cross',f'{n}, {a}',v])
print(len(cls),len(R))
json.dump(R,open(OUT,'w'))
