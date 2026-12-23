"""Reviewer's own: replay ledger rows at the head, one archive copy each, NULL per script.
usage: pin_check.py <repo> <head> <workers> <row-path>..."""
import ast,json,re,subprocess,sys,tempfile,shutil,time,os
from concurrent.futures import ThreadPoolExecutor
repo,head,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
def tree():
    d=tempfile.mkdtemp(prefix='pin'); p=subprocess.Popen(['git','-C',repo,'archive',head],stdout=subprocess.PIPE)
    subprocess.run(['tar','x','-C',d],stdin=p.stdout,check=True)
    e=dict(os.environ,GIT_AUTHOR_NAME='x',GIT_AUTHOR_EMAIL='x@x',GIT_COMMITTER_NAME='x',GIT_COMMITTER_EMAIL='x@x')
    subprocess.run('git init -q && git config gc.auto 0 && git config maintenance.auto false && git add -Af . && git commit -qm x',shell=True,cwd=d,check=True,env=e); return d
def run(d,s):
    t=time.time(); r=subprocess.run([sys.executable,s],cwd=d,capture_output=True,text=True,timeout=900); o=r.stdout+r.stderr
    return r.returncode,len(re.findall(r'^\s*FAIL\b',o,re.M)),time.time()-t,o[-300:]
def spot(src,qual,old):
    lines=src.split('\n'); hits=[]
    def walk(node,q):
        for c in ast.iter_child_nodes(node):
            if isinstance(c,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                nq=q+[c.name]
                if '.'.join(nq)==qual: hits.extend(i for i in range(c.lineno-1,c.end_lineno) if lines[i]==old)
                walk(c,nq)
            else: walk(c,q)
    walk(ast.parse(src),[]); return lines,hits
def job(p):
    d=tree()
    try:
        if p.startswith('NULL '):
            rc,f,t,o=run(d,p[5:]); return f'{p}: rc={rc} fails={f} {t:.0f}s'+('' if rc==0 else ' '+repr(o))
        row=json.load(open(f'{d}/{p}')); file,rest=row['anchor'].split(':',1); qual,op,_=rest.split()
        new=re.search(r'--pin-killed`: \S+ \(`(.*)`\) took',row['reason']).group(1); old=row['old']
        src=open(f'{d}/{file}').read(); lines,h=spot(src,qual,old)
        if len(h)!=1: return f'UNPLACED {p} hits={len(h)}'
        lines[h[0]]=old[:len(old)-len(old.lstrip())]+new; m='\n'.join(lines); ast.parse(m); open(f'{d}/{file}','w').write(m)
        rc,f,t,o=run(d,row['killed_by'])
        return f"{'KILLED' if rc else 'SURVIVED'} {rest} L{h[0]+1} by {row['killed_by']} rc={rc} fails={f} {t:.0f}s; row says {re.search(r'to (rc.*)$',row['reason']).group(1)}"
    except Exception as e: return f'ERROR {p} {e!r}'
    finally: shutil.rmtree(d,ignore_errors=True)
with ThreadPoolExecutor(n) as ex:
    for r in ex.map(job,sys.argv[4:]): print(r,flush=True)
