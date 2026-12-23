import json,subprocess,sys
g=lambda r:json.loads(subprocess.check_output(['git','show',f'{r}:{sys.argv[1]}']))
def rec(d):
    d=d.get('records',d); 
    return d if isinstance(d,dict) else {json.dumps(x.get('cell') or [x.get('module'),x.get('qualname'),x.get('state'),x.get('domain')]):x for x in d}
a,b=rec(g('2e6ed66c')),rec(g('be04001e'))
print(len(a),len(b),'removed',len(a.keys()-b.keys()),'added',len(b.keys()-a.keys()))
print(*sorted(a.keys()-b.keys()),sep='\n')
for k in a.keys()&b.keys():
    if a[k]!=b[k]: print('CHANGED',k,{f:(a[k].get(f),b[k].get(f)) for f in a[k].keys()|b[k].keys() if a[k].get(f)!=b[k].get(f)})
