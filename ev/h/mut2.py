import subprocess,sys,os,shutil,threading,queue,time
H=os.path.expanduser('~'); W=H+'/wt'; P='custom_components/heatpump_optimizer/'
S=['tests/features_surface.py']; D=['tests/debug_collect.py']
C=P+'coordinator.py';B=P+'debugger.py';I=P+'issues.py';V=P+'services.py';Y=['tests/typing_ruler.py']
SITES=[(C,6803,'RETURN_DEL',Y),(V,1197,'RETURN_DEL',Y),(B,158,'GUARD_OFF',D),(B,160,'GUARD_OFF',D),(B,162,'GUARD_OFF',D),(B,164,'RETURN_DEL',D)]+[(C,n,o,S) for n,o in((6024,'RETURN_DEL'),(6105,'RETURN_DEL'),(6775,'RETURN_DEL'),(6799,'GUARD_OFF'))]+[(I,102,'GUARD_OFF',S),(I,104,'GUARD_OFF',S)]+[(V,n,o,S) for n,o in((1131,'GUARD_OFF'),(1179,'BOOLOP'),(1179,'GUARD_OFF'),(1192,'BOOLOP'),(1192,'GUARD_OFF'))]
q=queue.Queue(); [q.put(m) for m in SITES]
def work(i):
    T=f'{H}/sl2_{i}'; shutil.copytree(W,T,symlinks=True,dirs_exist_ok=True)
    env={**os.environ,'PYTHONPATH':'tests/hastub'}
    while True:
        try: f,ln,op,cs=q.get_nowait()
        except queue.Empty: return
        src=open(f'{W}/{f}').read(); L=src.split('\n'); o=L[ln-1]; ind=o[:len(o)-len(o.lstrip())]
        nl={'GUARD_OFF':ind+'if False:','RETURN_DEL':ind+'pass','BOOLOP':o.replace(' and ',' or ',1)}[op]; n=f'{os.path.basename(f)}_{ln}_{op}'
        assert o.strip().startswith('if' if op!='RETURN_DEL' else 'return') and nl!=o,(n,o)
        L[ln-1]=nl; open(f'{T}/{f}','w').write('\n'.join(L)); t=time.time(); out='';rc=0
        for s in cs:
            r=subprocess.run(['node' if s.endswith('mjs') else sys.executable,s],cwd=T,env=env,capture_output=True,text=True); out+=r.stdout+r.stderr; rc=r.returncode
        open(f'{T}/{f}','w').write(src); open(f'{H}/ev/h/mut_{n}.log','w').write(out)
        fl=[l.strip()[:200] for l in out.splitlines() if l.strip().startswith(('FAIL ','Traceback','FAIL:')) and 'a16:' not in l]
        print(('KILLED' if rc else 'SURVIVED'),n,f'rc={rc} {time.time()-t:.0f}s',cs[-1],'|',' || '.join(fl[:3]),flush=True)
ts=[threading.Thread(target=work,args=(i,)) for i in range(4)]
[t.start() for t in ts];[t.join() for t in ts]; print('MUT-DONE')
