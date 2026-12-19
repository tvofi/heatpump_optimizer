import sys, re, subprocess, json
sys.path.insert(0, 'tools/audit')
import text_ledger as tl
SP=sys.argv[1]
ids=[l.split('\t')[0] for l in open(f'{SP}/chunks/c1_units.tsv')]
files=[]
for i in ids:
    f=i.split('#')[0]
    if f not in files: files.append(f)
units={}
for f in files:
    for u in tl.units_of(f, tl.read('.', f), 'D5'):
        units[u[0]]=u
missing=[i for i in ids if i not in units]
print('missing',len(missing), file=sys.stderr)
json.dump([units[i] for i in ids], open(f'{SP}/c1work/units.json','w'))
# C5 sentence lengths
out=open(f'{SP}/c1work/c5.tsv','w')
for i in ids:
    u=units[i]; t=re.sub(r'^\s*#:?\s?','',u[3],flags=re.M)
    for s in tl.sentences(t):
        n=len(s.split())
        if n>40: out.write(f'{i}\t{u[1]}\t{n}\t{s}\n')
