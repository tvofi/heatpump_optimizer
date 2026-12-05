import json,os,subprocess,sys,shutil,tempfile
spec=json.load(open(sys.argv[1])); head=sys.argv[2]; cmd=sys.argv[3]
base=tempfile.mkdtemp()
subprocess.run(f"git -C {os.path.expanduser('~/wt')} archive {head} | tar -x -C {base}",shell=True,check=True)
def run(d):
    r=subprocess.run(cmd,shell=True,cwd=d,capture_output=True,text=True,timeout=300)
    out=r.stdout+r.stderr
    fails=[l.strip() for l in out.splitlines() if 'FAIL' in l or 'Error' in l][:4]
    return r.returncode,fails,out.strip().splitlines()[-1:] 
rc,_,last=run(base); print("NULL rc",rc,last,flush=True)
for m in spec:
    f=m['file']; line=int(m['name'].split(':')[1])
    p=os.path.join(base,f); src=open(p).read().split('\n')
    orig=src[line-1]
    assert orig==m['old'], (m['name'],orig,m['old'])
    src[line-1]=m['new']; open(p,'w').write('\n'.join(src))
    try: rc,fails,last=run(base)
    except subprocess.TimeoutExpired: rc,fails,last='TIMEOUT',[],[]
    src[line-1]=orig; open(p,'w').write('\n'.join(src))
    print(('KILLED' if rc!=0 else 'SURVIVED'),m['name'],'rc',rc,'|',' || '.join(fails)[:400],flush=True)
