"""assemble.py: SITES.tsv from the readers' lines, overridden by judged.tsv (id, result, finding, note); counts must close at 589"""
import csv,glob,collections,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S=list(csv.DictReader(open('SITES_IN.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE)); R={}; bad=[]
for p in sorted(glob.glob('out/b[0-9].tsv')):
    for l in open(p):
        f=l.rstrip('\n').split('\t')
        if len(f)<3: bad.append((p,l[:80])); continue
        if f[0] in R: bad.append(('dup',p,f[0]))
        R[f[0]]=[f[1],'',' '.join(f[2:])]
if os.path.exists('judged.tsv'):
    for l in open('judged.tsv'):
        f=l.rstrip('\n').split('\t')
        if len(f)==4: R[f[0]]=f[1:]
reg={}
if os.path.exists('gapreg.tsv'):
    for l in open('gapreg.tsv'):
        f=l.rstrip('\n').split('\t'); reg[f[0]]=f[1:]
c=collections.Counter(); miss=[]; OK={'equivalent':{'equivalent','wrong','undecided'},'gap':{'equivalent','gap-live','gap-guarded','undecided','wrong'}}
with open('SITES.tsv','w') as o:
    o.write('id\tfile\tline\tsymbol\toperator\tledger\tmutant\tresult\tfinding\theld_by\tnote\n')
    for s in S:
        r=R.get(s['id'])
        if not r: miss.append(s['id']); continue
        if r[0] not in OK[s['verdict']]: bad.append((s['id'],s['verdict'],r[0]))
        c[s['verdict'],r[0]]+=1
        o.write('\t'.join([s['id'],s['file'],s['line'],s['symbol'],s['operator'],s['verdict'],s['mutant'],r[0],r[1],(reg.get(s['id']) or [''])[0],r[2]])+'\n')
print('examined',sum(c.values()),'of',len(S),dict(c)); print('missing',len(miss),miss[:20]); print('bad',bad[:20])
for k,r in sorted(R.items()):
    if r[0] in('wrong','undecided'): print(k,r)
