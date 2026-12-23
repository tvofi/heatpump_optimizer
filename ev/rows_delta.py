import json,os
h=os.path.expanduser('~/run/')
a={n:json.load(open(h+n+'.json'))['rows']['N-orphaned-handoff'] for n in('orph-old','orph-new')}
print('orphans',{k:v for k,v in a['orph-new'].items() if k not in('items','live_open_heads')})
o={n:{i['topic'] for i in r['items'] if i['orphaned'] is True} for n,r in a.items()}
print('old',len(o['orph-old']),'new',len(o['orph-new']),'new-not-old',sorted(o['orph-new']-o['orph-old']))
by={i['topic']:i['reason'] for i in a['orph-new']['items']}
print('discharged since old:',[(t,by.get(t)) for t in sorted(o['orph-old']-o['orph-new'])])
for n in('post-new','oct-new'):
    r=json.load(open(h+n+'.json'))['rows']['N-postreview-merge-red']
    print(n,{k:v for k,v in r.items() if k!='items'})
    for i in r['items']:
        if i['reddened_non_main']:
            p={c['name']:c['conclusion'] for c in i['parent1_checks']}
            print(' red',i['merge_sha'][:9],'parent conclusions',{k:p[k] for k in i['reddened_non_main']})
for n in('prw-new','act-new'):
    d=json.load(open(h+n+'.json')); print(n,'errors',d['errors'][:5])
    for k,r in d['rows'].items(): print(' ',k,{a:b for a,b in r.items() if isinstance(b,(int,float,dict,str)) and a not in('prs','enumerator')},'not_reached',r['not_reached'][:3])
