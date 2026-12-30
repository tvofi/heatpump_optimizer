"""clmut.py <tree>: closeout self-test with each part of the polish removed; then what the new rule refuses in the real dev/programme/ of a ref."""
import re,shutil,subprocess,sys,tempfile
T=sys.argv[1]; F='tools/audit/seat/closeout.py'; s=open(f'{T}/{F}').read()
V={'null':(None,None),
'no separator':('[-_]?(\\d+)','(\\d+)'),
'only round n':('1 <= int(m.group(1)) <= n','int(m.group(1)) == n'),
'basename only':('_ROUND_TAG_RE.finditer(rel)','_ROUND_TAG_RE.finditer(rel.rsplit("/",1)[-1])'),
'future rounds too':('1 <= int(m.group(1)) <= n','1 <= int(m.group(1))'),
'exemptions ignored':('if not path or _is_living_exempt(path, n):','if not path:')}
try:
    for n,(a,b) in V.items():
        t=s
        if a:
            if s.count(a)!=1: print(n,'NOT APPLIED',s.count(a)); continue
            t=s.replace(a,b)
        open(f'{T}/{F}','w').write(t)
        r=subprocess.run([sys.executable,F,'--self-test'],cwd=T,capture_output=True,text=True)
        o=(r.stdout+r.stderr).splitlines(); print('==',n,'rc',r.returncode,o[-1:],[x[:120] for x in o if 'FAIL' in x][:4],flush=True)
finally: open(f'{T}/{F}','w').write(s)
sys.path.insert(0,f'{T}/tools/audit/seat'); import closeout as c
class X:
    main='HEAD'
    def git(self,*a): return subprocess.run(['git','-C',T,*a],capture_output=True,text=True)
x=X(); l=c.living_round_docs(x,12); print('real tree, closing round 12:',len(l),'refused'); print('\n'.join(l)); print('unclassified:',c.unclassified_programme_docs(x,12))
