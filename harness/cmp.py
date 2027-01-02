import json,os,itertools
H=os.environ['HOME']+'/cov/features_inputs-'
def lines(c,n):
    d=json.load(open(f'{H}{c}-{n}/c.json'))['files']; return {(f,l) for f,v in d.items() for l in v['executed_lines']}, {(f,l) for f,v in d.items() for l in v['missing_lines']}
import re
r={(c,n):lines(c,n) for c in('ctrace','sysmon') for n in(1,2,3) if os.path.exists(f'{H}{c}-{n}/c.json')}
for k,(e,m) in r.items(): print(k,'covered',len(e),'missed',len(m))
C=[r[k][0] for k in r if k[0]=='ctrace']; S=[r[k][0] for k in r if k[0]=='sysmon']
print('in some old run, in no new run:',sorted(set.union(*C)-set.union(*S))[:5]); print('in every old, not in every new:',sorted(set.intersection(*C)-set.intersection(*S))[:5]); print('new only:',sorted(set.union(*S)-set.union(*C))[:5])
