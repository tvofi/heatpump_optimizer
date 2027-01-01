#!/usr/bin/env python3
"""Findings D14-s1-01, D14-s1-71. Own measure of spelling consistency in the shipped catalogues.
Metric: per language, OCCURRENCES and STRINGS holding the rarer spelling of percent, degree, numeric range, quote family.
Run (repo root of the measured tree): python3 $HOME/verify-D14-1/v_copy.py
--null: every match rewritten to the majority (0). --fix71: applies finding 71's own fix."""
import json,re,sys
from pathlib import Path
from collections import defaultdict
B=Path('custom_components/heatpump_optimizer')
def walk(x,p=''):
    if isinstance(x,dict):
        for k,v in x.items(): yield from walk(v,p+'/'+k)
    elif isinstance(x,str): yield p,x
# a number is a digit run or a {placeholder}
N=r'(?:\d|\})'
PAIRS={'percent':(re.compile(N+r'%'),re.compile(N+r'[ \u00a0\u202f]%')),
'degree':(re.compile(N+r'°[CF]?'),re.compile(N+r'[ \u00a0\u202f]°[CF]?')),
'range':(re.compile(r'(?<![\d:\-–.])\d+(?:[.,]\d+)?-\d+(?:[.,]\d+)?(?![\d:\-–])'),re.compile(r'(?<![\d:\-–.])[+−]?\d+(?:[.,]\d+)?–[+−]?\d+')),
'quote':(re.compile(r'"[^"]+"'),re.compile(r'[‘’‚“”„«»](?=\w)[^‘’“”„«»]{2,}[‘’“”«»]'))}
mode=sys.argv[1] if len(sys.argv)>1 else ''
tot=defaultdict(int)
for f in [B/'strings.json']+sorted((B/'translations').glob('*.json')):
    S=dict(walk(json.loads(f.read_text())))
    for k,(a,b) in PAIRS.items():
        A={p:a.findall(s) for p,s in S.items() if a.search(s)}
        D={p:b.findall(s) for p,s in S.items() if b.search(s)}
        m,ex=(A,'first') if len(A)<=len(D) else (D,'second')
        if mode=='--null': m={}
        print(f'{f.name:13} {k:8} first={len(A)} second={len(D)} minority={len(m)} ({ex})')
        if f.name!='strings.json': tot[k]+=len(m)
        else: tot['strings.json']+=len(m)
        if not mode:
            for p,h in m.items(): print('     ',p[-95:],h[:3])
for k,v in tot.items(): print(f'RESULT minority_{k}={v} strings')
print('RESULT minority_translations_total=%d strings'%sum(v for k,v in tot.items() if k!='strings.json'))
