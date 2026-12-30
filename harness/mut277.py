"""mut277.py <tree>: one mutant per check of the two pin functions 277b32a5ae wires, judged by the function called directly."""
import json,os,shutil,subprocess,sys,tempfile
T=sys.argv[1]; W=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(W+'/mut277.json')); L=[None]+M
RUN='''import sys
sys.path[:0]=["tests/hastub","tests","custom_components"]
import guard_pins as g
for f in ("_r12_batch_e_kill36_pins","_r12_batch_e_v13_pins"):
    if sys.argv[1] in ("",f):
        r=getattr(g,f)(); print(len(r),"checks; false:",[k[:90] for k,v in r.items() if not v])
'''
d=tempfile.mkdtemp(); c=d+'/t'; shutil.copytree(T,c,symlinks=True,ignore=shutil.ignore_patterns('.git','__pycache__','docs','dev'))
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':''}
for m in L:
    if m: q=f"{c}/{m['file']}"; s=open(q).read(); assert s.count(m['old'])==1,m['name']; open(q,'w').write(s.replace(m['old'],m['new']))
    r=subprocess.run([sys.executable,'-c',RUN,m['func'] if m else ''],cwd=c,capture_output=True,text=True,env=env); o=(r.stdout.strip() or 'RAISES '+r.stderr.strip()[-160:]).replace('\n',' | ')
    print('NULL' if not m else ('SURVIVED ' if r.returncode==0 and o.endswith('[]') else 'KILLED ')+m['name'],'::',o,flush=True)
    if m: open(q,'w').write(s)
shutil.rmtree(d)
