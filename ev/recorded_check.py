import json,subprocess,sys
sys.path.insert(0,'tests')
import closure
t=closure.recorded_table()
for ref in sys.argv[1:]:
    m=json.loads(subprocess.check_output(['git','show',ref+':tests/closures.json']))
    r=m.get('recorded')
    if r is None:
        print(ref,'has no recorded key in tests/closures.json'); continue
    diff=sorted(k for k in set(t)|set(r) if t.get(k)!=r.get(k))
    print(ref,len(t),len(r),'differ:',diff)
    for k in diff: print('  ',k,'head',t.get(k),'main',r.get(k))
