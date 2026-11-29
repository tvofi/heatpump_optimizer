import sys,re;sys.path.insert(0,'tests')
import case_select as C
t=C.load(); s='tests/features.py'; e=C.entry(t,s); src=open(s).read()
mods=sorted(set(re.findall(r'heatpump_optimizer\.(\w+)',open('tests/dst_checks.py').read())))
dst=[k for k in e['spans'] if k.startswith('v4.0.4 — the quarter snap')][0]
print('dst_checks names modules',mods)
# cheaper: compute direct+forward without full plan per file
for m in mods:
    f=f'custom_components/heatpump_optimizer/{m}.py'
    ids,l,_=C.plan(s,src,[f],t,base_blob=e['blob'],head_blob=e['blob'],event='pull_request',seed='x',fraction=0)
    print(f, 'DST span in plan:', ids is not None and dst in ids, l)
    sys.stdout.flush()
