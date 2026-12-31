import sys,os,time,subprocess,signal
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
W=Path.cwd(); sys.path.insert(0,str(W/'tests')); import mutation_table as m
D=Path(os.environ['HOME'])/'rv/p'
HEAD=("import subprocess, sys, os, threading\n"+f"sys.path[:0]=[{str(W/'tests')!r},{str(W/'tests/hastub')!r}]\n"+"from harness import Results\nR = Results('p')\n")
END="print('AFTER')\nsys.exit(R.close('P'))\n"
B={
'forgiven':"R.check('probe expected red', False)\nR.failures -= 1\n",
'saved_restored':"n=R.failures\nR.check('retry 1', False)\nR.failures=n\nR.check('retry 2', True)\n",
'forked_child':"p=os.fork()\nif p==0:\n    R.check('in child', False); os._exit(0)\nos.waitpid(p,0)\n",
'child_driver':"subprocess.run([sys.executable,'-c','import sys;sys.path[:0]=%r;from harness import Results;R=Results(\"c\");R.check(\"x\",False)' % sys.path[:2]])\n",
'other_module_counter':"import types\nM=types.ModuleType('m');M.R=Results('m');M.R.check('x',False)\n",
'rebound':"old=R\nR=Results('second')\nold.check('x',False)\n",
'thread':"t=threading.Thread(target=lambda:R.check('x',False));t.start();t.join()\n",
'crash':"raise RuntimeError('boom')\n",
'green':"R.check('ok',True)\n",
'red_baseline':"R.check('red on this machine', False)\n",
'patched_check':"R.check=lambda *a,**k:True\nR.check('x',False)\n",
'file':"R.check('file',os.path.isabs(__file__),__file__)\n",
}
for k,b in B.items(): (D/f'{k}.py').write_text(HEAD+b+END)
g=m.ScriptRun(0,0,0.0)
def one(k):
    a=m.run_script(f'{k}.py',D,60); s=m.run_script(f'{k}.py',D,60,stop=True)
    return k,(a.rc,a.failed,m.killed(k,a,g)),(s.rc,s.stopped,m.killed(k,s,g),m.killed(k,s,a),m.killed(k,a,a))
with ThreadPoolExecutor(3) as ex:
    for k,a,s in ex.map(one,B):
        print(k.ljust(22),'whole rc/failed/killed',a,'| stop rc/stopped/killed(green base)',s[:3],'own baseline: stop',s[3],'whole',s[4],'  <-- DIFFERS' if a[2]!=s[2] or s[3]!=s[4] else '')
