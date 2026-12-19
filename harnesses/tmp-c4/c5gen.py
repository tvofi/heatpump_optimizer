import json,re,subprocess,collections,os
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
WT=SP+'/wt'
H=open(SP+'/tmp-c4/c5h.txt').read().strip()
a=json.load(open(SP+'/tmp-c4/findings_draft.json'))
C5=json.load(open(SP+'/tmp-c4/c5.json'))
U=json.load(open(SP+'/tmp-c4/full.json'))
rows=collections.defaultdict(list)
for l in open(SP+'/tmp-c4/ledger_draft.tsv'):
    u,v,n=l.rstrip('\n').split('\t')
    if v=='fail:C5': rows[u.split('#')[0]].append(u)
def run(path):
    r=subprocess.run(H+' '+path,shell=True,cwd=WT,capture_output=True,text=True)
    return r.stdout.strip()
os.makedirs(SP+'/tmp-c4/c5p',exist_ok=True)
for f,uids in sorted(rows.items()):
    if f in a: continue
    src=open(WT+'/'+f).read()
    # perturb: split the first long sentence of the first unit every 25 words
    n,s=C5[uids[0]][0]
    words=s.split()
    new=src
    for k in range(25,len(words)-5,25):
        pat=r'(?<![\w])'+re.escape(words[k-1])+r'(?=[\s#]+'+re.escape(words[k])+r'(?![\w]))'
        m=list(re.finditer(pat,new))
        # pick the occurrence nearest the unit's line
        line=U[uids[0]][1]
        if not m: continue
        off=sum(len(x)+1 for x in new.split('\n')[:max(0,line-1)])
        mm=min(m,key=lambda x:abs(x.start()-off) if x.start()>=off else 10**9+abs(x.start()-off))
        new=new[:mm.end()]+';'+new[mm.end():]
    pp=SP+'/tmp-c4/c5p/'+f.replace('/','__')
    open(pp,'w').write(new)
    # the copy must keep the file's suffix for text_ledger
    before=run(f); after=run(pp)
    ids=', '.join('#'+u.split('#')[1]+' (L%s, %d words)'%(U[u][1],max(x[0] for x in C5[u])) for u in uids)
    d={"owning_seam":f,"criterion":"C5","class":"hygiene","severity":"low",
       "claim":"C5 (easy to understand: no sentence over 40 words) fails for %d unit(s) of %s: %s. Example (#%s): \"%s\""%(len(uids),f,ids,uids[0].split('#')[1],s[:300]+('...' if len(s)>300 else '')),
       "evidence":["%s:%s"%(f,U[u][1]) for u in uids],
       "harness":H+' '+f,
       "metric":"count of sentences over 40 words across the file's D5 comment units (text_ledger.units_of, '#' stripped, split at . ; ! ? and blank lines)",
       "perturbation":"copy with the first long sentence of #%s split every 25 words (a ';' inserted): before %s, after %s"%(uids[0].split('#')[1],before,after),
       "null_control":"same harness on tools/audit/seat/wt_sync.sh reads 0",
       "fix":"split each listed sentence at its clause boundaries",
       "_ba":(before,after,pp)}
    a[f]=d
    print(f,before,after)
json.dump(a,open(SP+'/tmp-c4/findings_draft.json','w'),indent=1)
