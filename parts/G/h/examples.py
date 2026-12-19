"""Every typed-input example in strings.json (a quoted or 'e.g.'/'for example'
literal holding a time HH:MM or '=' rule) must appear verbatim in the fi text
of the same key, since the parsers accept only the English grammar.
Prints each en example missing from fi, then RESULT missing=N."""
import sys,re
sys.path.insert(0,'/tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partG/h')
from flat import *
fn=sys.argv[1] if len(sys.argv)>1 else 'translations/fi.json'
s=load('strings.json'); f=load(fn)
pat=re.compile(r'"([^"{}]*\d{1,2}:\d{2}[^"{}]*)"|\'([^\'{}]*\d{1,2}:\d{2}[^\'{}]*)\'|(?:for example|e\.g\.|such as)\s+((?:[A-Za-z,\-]+\s+)?\d{1,2}:\d{2}-\d{1,2}:\d{2})')
miss=0;tot=0
for k,v in s.items():
    if not isinstance(v,str): continue
    for m in pat.finditer(v):
        ex=next(g for g in m.groups() if g); tot+=1
        if ex not in f[k]:
            miss+=1; print(k,'| en example:',repr(ex),'| fi:',f[k][:200])
print(f'RESULT examples={tot} missing={miss}')
