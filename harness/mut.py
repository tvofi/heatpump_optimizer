"""mut.py <name> <file> <old> <new> <cmd...>: plant one edit in a tree of its own, run, print rc and the FAIL lines"""
import subprocess,sys,os,shutil
name,f,old,new,*cmd=sys.argv[1:]
H=os.path.expanduser('~'); src=f'{H}/w/head'; t=f'{H}/w/mut-{name}'
subprocess.run(['git','-C',src,'worktree','add','-q','--detach',t,'3321d46d'],check=True)
if f!='-':
    p=f'{t}/{f}'; s=open(p).read(); n=s.count(old); assert n==1,(name,n)
    open(p,'w').write(s.replace(old,new))
e=dict(os.environ,PYTHONPATH=f'{t}/tests/hastub')
r=subprocess.run(cmd,cwd=t,env=e,capture_output=True,text=True)
o=(r.stdout+r.stderr).splitlines(); fails=[l.strip()[:230] for l in o if l.strip().startswith(('FAIL','XX','Traceback','AssertionError'))]
open(f'{H}/o/mut.txt','a').write(f'MUT {name}: rc={r.returncode} fails={len(fails)} last={[l for l in o if l.strip()][-1][:160]}\n'+''.join('    '+x+'\n' for x in fails[:4]))
