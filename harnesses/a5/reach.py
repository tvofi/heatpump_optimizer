import json,sys
d=json.load(open('tests/closures.json'))
rec=d.get('recorded',{})
for mod in sys.argv[1:]:
    p=f'custom_components/heatpump_optimizer/{mod}.py'
    s=[k for k,v in d['closures'].items() if p in v]
    print(mod, len(s))
    for k in s:
        r = rec.get(k, {}) if isinstance(rec, dict) else {}
        print('   ',k, r.get('seconds') if isinstance(r,dict) else r)
