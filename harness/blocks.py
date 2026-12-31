"""Blocks of the long scripts from the stamped logs: seconds per top-level section, and per section run with its forced producers kept out of view."""
import json,os,re
out={}
for s in ('entities','features','features_plan'):
    p=f'meas/{s}.txt'
    if not os.path.exists(p): continue
    T=[l.split('\t',1) for l in open(p).read().split('\n') if '\t' in l]
    end=[float(t) for t,b in T if b.startswith('END')]
    ts=[(float(t),b[3:].strip()) for t,b in T if b.startswith('-- ')]
    if not end: print(s,'still running at',T[-1][0]); continue
    e=end[0]; cut=[t for t,_ in ts]+[e]; d=sorted(((cut[i+1]-cut[i],ts[i][1][:66]) for i in range(len(ts))),reverse=True)
    print(s,'wall %.0f s, sections %d, %s'%(e,len(ts),[b for t,b in T if b.startswith('END')][0])); [print('   %5.0f s  %s'%x) for x in d[:5]]
    out[f'tests/{s}.py']=[x/sum(a for a,_ in d) for x,_ in d]
json.dump(out,open('blocks.json','w'))
for f in sorted(os.listdir('meas')):
    if re.match(r'(fi|features_inputs|config_flow)',f) and f.endswith('.txt'): print(f,open('meas/'+f).read().rstrip().split('\n')[-1])
