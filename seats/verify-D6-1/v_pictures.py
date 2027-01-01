#!/usr/bin/env python3
"""D6-s2-03: every sentence a picture shows (transcribed in pictures.tsv beside this file) looked up, whitespace and quote normalised, in the texts production ships now.
Metric: per picture, transcribed sentences absent from strings.json and the integration's Python sources; controls: the same count for the product's own page sentences is 0 by construction.
Run from the tree root: python3 $HOME/verify-D6-1/v_pictures.py"""
import collections, glob, json, os, re
n=lambda t: re.sub(r'[^a-z0-9åäö°%.,:;()/-]+','',t.lower())
S=json.load(open('custom_components/heatpump_optimizer/strings.json')); hay=[]
def w(o): [w(v) for v in o.values()] if isinstance(o,dict) else hay.append(o)
w(S); H=n(' '.join(hay)+' '+' '.join(open(f).read() for f in glob.glob('custom_components/heatpump_optimizer/*.py')))
c=collections.OrderedDict()
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pictures.tsv'),encoding='utf-8'):
    if '\t' not in l: continue
    p,t=l.rstrip('\n').split('\t',1); q=[x for x in re.split(r'(?<=[.!?]) +',t) if len(x)>25 and '[?]' not in x]
    d=c.setdefault(p,[0,[]]); d[0]+=len(q); d[1]+=[x for x in q if n(x) not in H]
for p,(k,m) in c.items():
    print(f'RESULT {p}_sentences_gone={len(m)} of {k}')
    for x in m[:4]: print('   ',x[:170])
g=open('docs/img/readme/make_readme_figures.py').read(); print('RESULT how_it_works_pictured_text_in_generator=',int('Tibber + learned prior' in g),'now:',re.findall(r"Tibber or[^'\"]*",g))
for f in sorted(glob.glob('docs/img/readme/how-it-works*.svg')): print(f,'says "Tibber + learned prior":','Tibber + learned prior' in open(f).read())
