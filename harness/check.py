import json,glob,os
def L(f): j=json.load(open(f)); [j.pop(k,None) for k in ('cpu','longest_s','tree')]; return j
for d in ('-10','7'):
    a=L(f'out/i1_head_field_{d}_typical_1_p1.json'); b=L(f'out/null_headb_field_{d}_typical_1_p1.json'); print('null',d,a==b)
st=set(); w=[]; n=0
for f in glob.glob('out/*.json'):
    j=json.load(open(f)); n+=1; st|=set(j['status']); w.append((j['longest_s'][0],j['longest_s'][1],os.path.basename(f)))
log=open('run/lives.log').read().split('\n')
print(n, 'jobs; rc0', sum(' rc=0 ' in l for l in log), 'stderr files', len(glob.glob('out/*.err')), st); print(sorted(w)[-6:])
for t in ('head','v1135','v1120'): print(t, max(x for x in w if f'_{t}_' in x[2]))
