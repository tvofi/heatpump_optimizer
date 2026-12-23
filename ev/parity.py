import os,sys,json,subprocess,importlib.util
S=os.environ['S']
def L(n,p):
  s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
h=L('h',S+'/head/tools/audit/seat/ref_privacy.py')
j=S+'/head/tools/policy/_probe_export.mjs'
open(j,'w').write(open(S+'/head/tools/policy/policy_lint.mjs').read()+'\nexport {backtrackingCases as _bc, ATTRIBUTION as _at}\n')
try: out=subprocess.run(['node','--input-type=module','-e','const m=await import(process.env.MJ);console.log(JSON.stringify(m._at.map(([n,r])=>[n,m._bc(r.source)])))'],capture_output=True,text=True,env={**os.environ,'MJ':'file://'+j})
finally: os.remove(j)
if out.returncode: print(out.stderr[-1500:]); sys.exit(1)
js={n:{tuple(c) for c in cs} for n,cs in json.loads(out.stdout.splitlines()[-1])}
tot=d=0
for n,r in h._ATTRIBUTION:
  a=set(h.backtracking_cases(r.pattern)); tot+=len(a); d+=len(a^js[n]); print(n,len(a),len(js[n]))
print(f'RESULT parity cases={tot} differ={d}')
import re
blind=re.compile(r'^x:[^\r\n]*foo[a-z]*@',re.M)
import time
t=time.process_time(); blind.search('x:'+'foo'*13333+'!'); q=time.process_time()-t
print(f'RESULT blind-spot shape: run of "foo" costs {q:.2f}s at 40000 chars; probe slow list = {h._slow_cases((("blind",blind),))}')
