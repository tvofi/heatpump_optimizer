import json,os,collections,random,re
H=os.environ['HOME']
F=json.load(open(H+'/FINDINGS.json'));V=json.load(open(H+'/work/votes.json'));R=json.load(open(H+'/work/rows.json'))
hi={'high','critical'}
def why(f):
    i=f['id'];v=V[i][0];r=R.get(i);w=[]
    if f['severity'] in hi or v.get('severity') in hi: w.append('sev')
    if v['vote'] not in('verify','weaken'): w.append('vote:'+v['vote'])
    if not r: w.append('norow')
    else:
        if r['reproduced']!='yes': w.append('repro:'+str(r['reproduced'])[:20])
        if r['perturbation']!='moved': w.append('pert:'+str(r['perturbation'])[:20])
        if str(r.get('null')).startswith(('fails','not run')): w.append('null')
        if re.search(r'SEK|cost|gain|saving|\bms\b|seconds|\bs\b|%',str(f['evidence'].get('unit'))) and str(r.get('null')).startswith('not stated'): w.append('nonull-cost')
    return w
if __name__=='__main__':
    c=collections.defaultdict(list)
    for f in F:
        w=why(f)
        if w: c[f['id'].split('-')[0]].append((f['id'],w))
    for d in 'D2 D16 D0 D8 D12 D17 D1 D9 D4 D10 D14 D7 D11 D13 D6 D5'.split():
        L=c[d]; n=[x for x in L if x[1]!=['norow']]
        print(d,'must',len(L),'norow-only',len(L)-len(n),' '.join(f"{i}[{','.join(w)}]" for i,w in n))
    json.dump([f['id'] for f in F if not why(f)],open(H+'/work/clean.json','w'))
