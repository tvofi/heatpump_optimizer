#!/usr/bin/env python3
"""D5-s6-39 independent: list each unit the finder calls bare, with the cited words in context, and test whether
the same FILE binds that token to a group id / issue elsewhere (then a reader of the code alone can resolve it).
Run from the baseline tree root: python3 $HOME/verify-D5-6/bare_units.py [-v]"""
import re,sys,collections
from pathlib import Path
sys.path.insert(0,'tools/audit'); import text_ledger as T
BARE=re.compile(r"\b(?:CARRY|[Cc]arry|[Cc]arries) \d+\b|\bP\d{3}\b|\bK\d+ \([a-z]\)")
GID=re.compile(r"\bR\d+-[A-Z]|#\d{3,}|\b00\d\d\b|[Dd]ecision|\bD\d+-|\bRCA r\d")
flat=lambda t:" ".join(re.sub(r"(?m)^\s*(?:#:?|//|\*)\s?"," ",t).split())
n=v=bound=0; per=collections.Counter()
for l in open(Path.home()/'verify-D5-6/v1/mech_base.txt'):
    m=re.match(r"UNIT (\S+?)#(\w+) line=(\d+) bare '(.*)'",l)
    if not m: continue
    rel,tok=m[1],m[4]; n+=1; per[rel]+=1
    src=Path(rel).read_text(); u=[x for x in T.units_of(rel,src,'D5') if x[0]==f'{m[1]}#{m[2]}'][0]
    t=flat(u[3]); t2=re.sub(r"`[^`]*`","",t); hit=[BARE.sub(lambda x:'<<'+x[0]+'>>',t2[max(0,x.start()-45):x.end()+45]) for x in BARE.finditer(t2)]
    lines=src.split('\n'); b=[i+1 for i,s in enumerate(lines) if re.search(re.escape(tok)+r'\b',s,re.I) and GID.search(s)]
    bound+=bool(b); print(rel.split('/')[-1],m[3],tok,'BOUND' if b else '-',b[:2],'|',' || '.join(hit[:2]))
print(f'RESULT listed={n}\nRESULT token_bound_in_same_file={bound}\nRESULT unresolved_in_file={n-bound}\nRESULT files={len(per)}')
