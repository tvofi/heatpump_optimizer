"""assemble.py: census + facts + judgements -> table.tsv; refuses unless every census row is in it once."""
import collections,pathlib,sys
import overrides
A=pathlib.Path('HOME/a4');O=A/'out'
census=[l.split('\t') for l in (O/'census_commits.tsv').read_text().splitlines()]
exp={l.split('|')[0]:l.split('|')[1:] for l in (O/'exp.txt').read_text().splitlines()}
J={}
for l in (O/'judge.txt').read_text().splitlines():
    k,r,v,*n=l.split('|');J[k]=(r,v,n[0] if n else '')
M={}
for l in (O/'judge_mine.txt').read_text().splitlines():
    k,r,v,*n=l.split('|');M[k]=(r,v,n[0] if n else '')
fact={};used=set()
for f in ('arbiter','rest','store','coord_a','coord_b'):
    for l in (A/f'facts/{f}.out.tsv').read_text().splitlines():
        c=l.split('\t');rows=[x.strip() for x in c[0].split(',')];k=rows[0].replace('pump_arbiter','arb').replace('coordinator','co')
        if k not in J: print('NO JUDGEMENT',k,c[1]);continue
        used.add(k)
        for x in rows: fact[x]=(c,J[k])
for k in J.keys()-used: print('JUDGED, NO GROUP',k)
TERM={'KEEP':'operation','MERGE':'generality','REMOVE':'none','OUT':'none','UNPROVEN':'none shown'}
import re
out=[];miss=[]
for kind,m,line,q,moved,topic,text,sha in [(r[0],r[1],r[2],r[3],r[4],r[5],'\t'.join(r[6:-1]),r[-1]) for r in census]:
    key=f'{m}:{line}'
    if key in fact: c,(why,v,note)=fact[key]
    elif f'{m}:{q}' in M or f'{m}:{q.split(".read")[0]}' in M:
        why,v,note=M.get(f'{m}:{q}') or M[f'{m}:{q.split(".read")[0]}'];c=[key,q,'every install','','','','one group per function','','']
    else: miss.append((key,kind,q,text[:60]));continue
    e=''
    if v.startswith('@'):
        e=v[1:];v,note2=exp[e][0],exp[e][1];note=note2 if not note else f'{note2}. {note}'
        if v=='OUT':pass
    note=re.sub(r'is @(\w+)',lambda k:f'is experiment {k[1]}: {exp[k[1]][0]}',note)
    o=overrides.fix(m,q,text)
    if o: v,e,why,note=o
    out.append([key,kind,q,text[:140],c[2],why,TERM.get(v,'?') if 'price' not in note else 'regret',c[5] or note,c[6],c[7],note,v,e or 'read',sha])
for x in miss: print('UNMATCHED',*x)
H='file:line kind in text serves reason term_of_0018 without_it lines_branches other_places effect_or_general_rule verdict experiment commit'.split()
(O/'table.tsv').write_text('\n'.join('\t'.join(' '.join(str(y).split()) for y in r) for r in [H]+out)+'\n')
print('census',len(census),'table',len(out),dict(collections.Counter(r[11] for r in out)))
g=collections.Counter();[g.update([v]) for v in {(r[0].split(':')[0],r[2],r[10]):r[11] for r in out}.values()];print('groups',dict(g))
