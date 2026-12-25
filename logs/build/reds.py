"""reds.py: per arm and script, the FAIL lines and last traceback line that the null run does not print."""
import pathlib,re
A=pathlib.Path('HOME/a4');null=A/'logs/null1'
def bad(p):
    if not p.exists(): return None
    t=p.read_text(errors='replace').splitlines()
    return [re.sub(r'\d+\.\d+|0x\w+','#',l.strip())[:170] for l in t if re.match(r' *(FAIL|not ok)|\w*(Error|Exception)\b.*:',l)]
for d in sorted((A/'exp/e3b').iterdir()):
    if not d.is_dir(): continue
    arm,s=d.name.split('-',1);n=bad(null/f'{s}.log');b=bad(d/f'{s}.log')
    if b is None: continue
    new=[x for x in b if x not in (n or [])]
    print(d.name,(d/'summary.txt').read_text().split()[1:2],'new reds',len(new),'null',None if n is None else len(n)); [print('    ',x) for x in new[:3]]
