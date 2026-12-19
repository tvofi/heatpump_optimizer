"""Quoted option references in de.json units of chunk c_de_00: does each quoted label exist as a de.json label (data/name/title/menu/selector option/entity name)?"""
import json,re,sys
S=sys.argv[1]; P='custom_components/heatpump_optimizer/translations/'
de=json.load(open(P+'de.json'))
labels=set()
def walk(v,p):
    if isinstance(v,dict):
        for k,x in v.items(): walk(x,p+(k,))
    elif isinstance(v,str):
        if any(t in p for t in ('data','options','menu_options','name','title','state')) and 'data_description' not in p and 'description' != p[-1]:
            labels.add(v.strip())
walk(de,())
m={r['uid']:r for r in json.load(open(S+'/tmp_c_de_00/map.json'))}
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_de_00')]
for n,i in enumerate(ids):
    s=m[i]['de']
    for q in re.findall(r'„([^“]+)“',s):
        ok=q in labels or q.rstrip('.') in labels
        if re.search(r'^\{|^\d|^[a-z_]+$|:\s|\d\d:\d\d',q) and not ok: ok='n/a'
        print(n,ok,repr(q),'|',m[i]['kp'])
