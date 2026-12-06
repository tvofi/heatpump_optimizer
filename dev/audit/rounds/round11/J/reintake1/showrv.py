import json,sys
d=json.load(sys.stdin)
for f in d['rows']:
    print('=====', f.get('id'))
    for k,v in f.items():
        s=json.dumps(v) if not isinstance(v,str) else v
        print(' ',k,':',s[:1500])
