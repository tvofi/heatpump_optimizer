import subprocess,sys,os,concurrent.futures as cf
H=os.path.expanduser('~');R=os.environ['REPO']
L='tools/audit/seat/hooks/liveness.py';T='tools/audit/seat/train.sh'
A='    ref = re.sub(r"^(refs/remotes/)?origin/", "refs/heads/", head_ref)\n'
local='''    _l = subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", head_ref], capture_output=True, text=True)
    if _l.returncode == 0: return _l.stdout.strip()
'''
noorig='''    if subprocess.run(["git", "-C", repo, "remote"], capture_output=True, text=True).stdout.strip() == "":
        _l = subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", head_ref], capture_output=True, text=True)
        return _l.stdout.strip() or None
'''
M={'null-L':(L,None,None),'null-B1':(T,None,None),
'L1-local-ref-first':(L,A,local+A),'L2-local-ref-if-no-origin':(L,A,noorig+A),
'T1-lease-refusal-ignored':(T,'2>&1) || die "$lease_note"','2>&1) || :'),
'T2-files-not-removed':(T,"PR_AFTER_REAP='rm -f \"$pidfile\" \"$lease_reg\"'","PR_AFTER_REAP=':'"),
'T3-fetch-other-ref':(T,'git -C "$1" fetch -q origin main 2>/dev/null','git -C "$1" fetch -q origin nomain 2>/dev/null'),
'T4-child-not-from-checkout':(T,'  cd "$checkout" || exit 2\n  # shellcheck','  cd / || exit 2\n  # shellcheck')}
drv='''import sys
sys.path.insert(0,"tools/audit/seat")
import merge_train as m
n=[0,0]
def check(name,cond):
    n[not cond]+=1
    if not cond or name.startswith("B1 "): print("  "+("ok  " if cond else "FAIL")+" "+name)
m._queue_self_test(check)
print(f"queue rows: {n[0]} ok, {n[1]} failed")
'''
def go(a):
    end,sha,k=a;f,o,nw=M[k];w=f'{H}/m-{end}-{k}'
    subprocess.run(['git','-C',R,'worktree','add','-q','--detach',w,sha],check=True)
    if o:
        p=f'{w}/{f}';s=open(p).read();assert s.count(o)==1,(k,s.count(o));open(p,'w').write(s.replace(o,nw))
    cmd=['python3','-I',L,'--self-test'] if f==L else ['python3','-c',drv]
    r=subprocess.run(cmd,cwd=w,capture_output=True,text=True,timeout=600)
    out=[x for x in r.stdout.splitlines() if 'FAIL' in x or 'failed' in x or ' B1 ' in x]
    if r.returncode not in(0,1) or not out: out.append(r.stderr[-600:])
    return f'== {end} {k} rc {r.returncode}\n'+'\n'.join(x[:230] for x in out)
jobs=[(e,s,k) for k in M for e,s in(('base','62196b68ea'),('head','3614f1660a'))]
# worktree add serialised by git's own lock is not guaranteed: 3 at a time, box has 4 cores
with cf.ThreadPoolExecutor(3) as ex:
    for f in [ex.submit(go,j) for j in jobs]:
        try: print(f.result(),flush=True)
        except Exception as e: print('ERR',repr(e)[:500],flush=True)
