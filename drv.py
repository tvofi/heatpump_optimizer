import json, os, subprocess, sys, time
H=os.path.expanduser('~'); fx=sys.argv[1]; rounds=int(sys.argv[2]); extra=sys.argv[3:]
py=H+'/v13/bin/python'
out=open(f'{H}/r/{fx}.jsonl','a')
arms=os.environ.get('ARMS','M,H,S,HS,M2').split(',')
for r in range(rounds):
    # arm order rotates each round, so no tree always runs in the same slot
    for t in arms[r%len(arms):]+arms[:r%len(arms)]:
        root=f'{H}/trees/{t}'
        env={**os.environ,'PYTHONPATH':root+'/tests/hastub','HASTUB_TZ':json.load(open(f'{root}/tests/replay/{fx}.json')).get('time_zone') or 'UTC'}
        for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): env[v]='1'
        t0=time.time()
        p=subprocess.run([py,root+'/tests/replay.py','--one',f'{root}/tests/replay/{fx}.json',*extra],capture_output=True,text=True,env=env,cwd=root)
        line=next((l for l in p.stdout.splitlines() if l.startswith('<<<replay-json>>>')),None)
        rec={'round':r,'tree':t,'rc':p.returncode,'wall':round(time.time()-t0,1)}
        if line:
            o=json.loads(line[17:]); rec.update(o['cost']); rec['cycles']=o['cycles']
        else: rec['err']=p.stderr[-300:].replace(H,'~')
        out.write(json.dumps(rec)+'\n'); out.flush(); print(rec,flush=True)
