import subprocess,os,concurrent.futures as cf
H=os.path.expanduser('~');L='tools/audit/seat/hooks/liveness.py'
A='    ref = re.sub(r"^(refs/remotes/)?origin/", "refs/heads/", head_ref)\n'
call='''    try: _l = subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", head_ref], capture_output=True, text=True, timeout=15)
    except (ValueError, OSError, subprocess.TimeoutExpired): return None
    if _l.returncode == 0%s: return _l.stdout.strip()
'''
M={'L1-local-ref-first':call%'','L2-local-ref-if-no-origin':call%' and not subprocess.run(["git", "-C", repo, "remote"], capture_output=True, text=True).stdout.strip()'}
def go(a):
    e,k=a;w=f'{H}/m-{e}-{k}';p=f'{w}/{L}'
    subprocess.run(['git','-C',w,'checkout','-q','--',L],check=True)
    s=open(p).read();assert s.count(A)==1;open(p,'w').write(s.replace(A,M[k]+A))
    r=subprocess.run(['python3','-I',L,'--self-test'],cwd=w,capture_output=True,text=True)
    return f'== {e} {k} rc {r.returncode}\n'+'\n'.join(x for x in r.stdout.splitlines() if 'FAIL' in x or ' failed' in x)+('\n'+r.stderr[-400:] if r.stderr else '')
with cf.ThreadPoolExecutor(4) as ex:
    print('\n'.join(ex.map(go,[(e,k) for k in M for e in('base','head')])))
