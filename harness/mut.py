import subprocess as sp,os,re,shutil,time
from concurrent.futures import ThreadPoolExecutor
S='REPO'; src=open(S+'/tests/closure.py').read()
def cut(a,b=''): assert src.count(a)==1,(src.count(a),a); return src.replace(a,b)
M={'control':src,
'missing shard':cut('faults += [f"shard {k}/{n} is missing" for k in range(1, n + 1) if not seen[k]]','pass'),
'doubled shard':cut('faults += [f"shard {k} came {c} times" for k, c in sorted(seen.items()) if c > 1]','pass'),
'never recorded':cut('faults += [f"{s}: never recorded" for s in scripts if not ran[s]]','pass'),
'recorded twice':cut('faults += [f"{s}: recorded {c} times" for s, c in sorted(ran.items()) if c > 1]','pass'),
'not of roster':cut('faults += [f"{s}: not of the roster" for s in sorted(set(ran) - set(scripts))]','pass'),
'wrong of':cut('if r["of"] != n:','if False:'),'other tree':cut('if r["tree"] != tree:','if False:'),
'hash':cut('if _sha256(d / name) != r["recordings"][s]:','if False:'),
'no receipt':cut('faults.append(f"{d.name}: no readable receipt ({type(exc).__name__})")','pass'),
'refusal returns 0':cut('            print(f"shard-join: REFUSE {f}", file=sys.stderr)\n        return 1','            print(f"shard-join: REFUSE {f}", file=sys.stderr)\n        return 0'),
'matrix':cut('faults.append(f"the matrix ran shards {matrix}, the plan has 1..{n}")','pass'),
'price 0 when unknown':cut('return {s: {"seconds": known.get(s, default)} for s in scripts}','return {s: {"seconds": known.get(s, 0.0)} for s in scripts}')}
def one(kv):
    i,(n,t)=kv; w=f'BOX/eq/m{i}'; sp.run(['git','worktree','add','-q','--detach',w,'handoff-wip/r13-ci-time-2'],cwd=S,check=True)
    open(w+'/tests/closure.py','w').write(t); t0=time.time(); p=sp.run('eval "$(bash .claude/hooks/session-start.sh --env-lines)"; python3 tests/closure.py selftest',shell=True,executable='/bin/bash',cwd=w,capture_output=True,text=True)
    red=[l.strip()[:110] for l in p.stdout.splitlines() if re.match(r'\s*FAIL',l)]; sp.run(['git','worktree','remove','--force',w],cwd=S); return n,p.returncode,len(red),red[:1],round(time.time()-t0)
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(one,enumerate(M.items())): print(*r,flush=True)
