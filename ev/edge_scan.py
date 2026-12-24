import json,os,re,collections as C
W=os.path.expanduser('~/w/'); P=os.path.expanduser('~/cut/dev/audit/rounds/round12/plan/')
new={g['group'][4:]:g for g in json.load(open(W+'r_cut.json'))['groups']}
S={g:new[g]['resume']['stage'] for g in new}
def cl(g,seen):
    for a in new[g]['after']:
        a=a[4:]
        if a not in seen: seen.add(a); cl(a,seen)
    return seen
s=open(P+'TEXT-PLACEMENT.md').read(); sec=re.split(r'\n## ',s)
sets={}
body=[x for x in sec if x.startswith('Sets named')][0]
for l in body.split('\n'):
    m=re.match(r'\W*(set \d+)\W+(.*)',l)
    if m: sets[m[1]]=m[2]
print('sets',len(sets)); print(body[:500]); w=[x for x in sec if x.startswith('What each')][0]
names=sorted(new,key=len,reverse=True)
def grp(t):
    out=set()
    for tok in re.split(r'[,|()]',t):
        tok=tok.strip().strip('`').replace('R12-','')
        if tok in new: out.add(tok)
    return out
miss=C.Counter(); ex={}; place={}; n=0; dup=C.Counter()
for x in sec:
    if not (x.startswith('Late') or x.startswith('Issues')): continue
    hdr=None
    for l in x.split('\n'):
        if not l.startswith('|'): continue
        c=[q.strip() for q in l.strip('|').split(' | ')]
        if hdr is None: hdr=[q.strip('| ') for q in c]; continue
        if set(l)<=set('|- '): continue
        r=dict(zip(hdr,[q.strip('| ') for q in c])); n+=1
        k=r.get('finding') or r.get('issue') or c[0]; pl=r['placed in']; ch=r['changed by']
        dup[k]+=1; place[k]=pl
        m=re.match(r'set \d+',ch); g=grp(sets[m[0]] if m else ch)
        if m and not g: print('unparsed',ch)
        if pl not in new: print('placed in unknown',k,pl); continue
        c2=cl(pl,set())
        for a in g:
            if a!=pl and S[a]!='done' and a not in c2: miss[(pl,a)]+=1; ex.setdefault((pl,a),[]).append(k)
        own=[q for q in new if k.lstrip('#') in list(map(str,new[q]['findings']))+list(map(str,new[q]['issues']))]
        if own!=[pl]: print('owner mismatch',k,pl,own)
print('rows',n,'dup',[k for k,v in dup.items() if v>1])
for k,v in miss.items(): print('MISSING EDGE',k,S[k[1]],v,ex[k][:8])
late=[f for q in new if q.startswith('TEXT-') for f in list(map(str,new[q]['findings']))+['#'+str(i) for i in new[q]['issues']]]
nt=[(q,f) for q in new if q.startswith('TEXT-') for f in map(str,new[q]['findings']) if f not in place]
print('text findings without a row',len(nt),C.Counter(q for q,f in nt)); print('text issues without row',[(q,i) for q in new if q.startswith('TEXT-') for i in new[q]['issues'] if '#'+str(i) not in place and str(i) not in place])
print(w[:300])
# full path overlap
opn=[g for g in new if S[g]!='done']
for t in [g for g in new if g.startswith('TEXT-')]:
    c=cl(t,set())
    for g in opn:
        if g==t or g in c or t in cl(g,set()) or (g.startswith('TEXT-') and g<t): continue
        sh=set(new[t]['files'])&set(new[g]['files'])
        if sh: print('OVERLAP',t,'<->',g,S[g],[f.split('/')[-1] if 'custom' in f else f for f in sorted(sh)][:8])
