"""Plant faults in the recording shards: real derive_closures.sh and closure.py; only `record` is a stand-in that sleeps."""
import subprocess,sys,os,json,tempfile,shutil,time,pathlib,textwrap
HOME=pathlib.Path(os.environ['HOME']); PY=sys.executable
def run(tree,fault='',scripts=None,secs=None,shard=None,out=None,lanes='3',unrec=()):
    T=pathlib.Path(tempfile.mkdtemp(dir=HOME)); stub=T/'py'; log=T/'log'; out=out or T/'out'
    (T/'in').write_text(''.join(s+'\n' for s in scripts)); (T/'secs').write_text(json.dumps(secs or {}))
    stub.write_text(f'''#!/bin/bash
if [ "$1" = tests/closure.py ] && [ "$2" = record ]; then
  s=$3; o=$5
  case "$FAULT" in kill:$s) kill -9 $PPID; exit 9;; refuse:$s) exit 9;; esac
  echo "S $s $(date +%s.%N)" >> {log}
  {PY} -c "import json,sys,time; time.sleep(json.load(open('{T}/secs')).get('$s',0.2))"
  echo "E $s $(date +%s.%N)" >> {log}
  printf '{{"script":"%s","rc":0,"seconds":1,"files":["%s"]}}' "$s" "$s" > "$o/$(basename $s).json"; exit 0
fi
if [ "$1" = tests/gate_lock.py ]; then echo ok; exit 0; fi
{PY} "$@"; rc=$?
if [ "$2" = lane-plan ]; then d="${{@: -1}}"; case "$FAULT" in
  dropunit) rm "$d/$(ls $d | grep unit | tail -1)";; dupunit) cp $d/unit.0001 $d/unit.9999;; nolanes) : > $d/lanes;; esac; fi
exit $rc
'''); stub.chmod(0o755)
    env={**os.environ,'PYTHON':str(stub),'FAULT':fault,'CI':'true','DERIVE_LANES':lanes,'TMPDIR':str(T)}; env.pop('HPO_SLOT_LABEL',None)
    a=time.time(); r=subprocess.run(['bash','tests/derive_closures.sh','--scripts-from',str(T/'in'),*(['--shard',shard] if shard else []),'--record-only','--out-dir',str(out)],cwd=tree,env=env,capture_output=True,text=True)
    n={}
    for l in (log.read_text().splitlines() if log.exists() else []):
        if l[0]=='S': n[l.split()[1]]=n.get(l.split()[1],0)+1
    return r.returncode,round(time.time()-a,1),n,(r.stdout+r.stderr),out
if __name__=='__main__':
    P1,P2=HOME/'wt/p1',HOME/'wt/p2'
    sys.path.insert(0,str(P2/'tests')); sys.path.insert(0,str(P2/'tests/hastub')); import closure
    rec=closure.recorded_table(); S=[s for s in closure.test_scripts() if s in rec and pathlib.Path(s).name not in closure.SLOW_GATED][:14]
    for tree,name in((P1,'p1'),(P2,'p2')):
        for f in ('','kill:'+S[3],'refuse:'+S[3]) + (('dropunit','dupunit','nolanes') if name=='p2' else ()):
            rc,w,n,o,_=run(tree,f,S); print(name,f or 'none','rc',rc,'ran',len(n),'twice',[s for s in n if n[s]>1],'|',(o.strip().splitlines() or [''])[-1][:110])
    # a script that takes far longer than recorded: the plan is drawn from the recordings, the sleeps are 1/400 of them
    for grow in (1,2,4):
        sl={s:max(.02,rec[s]['seconds']/400) for s in S}; big=sorted(S,key=lambda s:-sl[s])[3]; sl[big]*=grow
        print('grow x%d of %s:'%(grow,big),{k:run(t,'',S,sl)[1] for k,t in(('p1',P1),('p2',P2))},'sum/3 %.1f longest %.1f'%(sum(sl.values())/3,max(sl.values())))
    # bad recorded times, and a script nobody measured
    for bad in (float('nan'),float('inf'),-5,0,'x',1e300,None):
        t={s:dict(rec[s]) for s in S}; t[S[0]]['seconds']=bad
        pr=closure.shard_prices(S+['tests/new_one.py'],t); u=closure.lane_units(S+['tests/new_one.py'],pr); p=closure.shard_plan(S+['tests/new_one.py'],t)
        fl=lambda x:sorted(s for g in x for s in g)
        print('time',bad,'units whole',fl(u)==sorted(S+['tests/new_one.py']),'shards whole',fl(p)==sorted(S+['tests/new_one.py']),len(p),'new at unit',[i for i,g in enumerate(u) if 'tests/new_one.py' in g],'of',len(u))
    # shards: real receipts, then damage
    tree=subprocess.run(['git','rev-parse','HEAD^{tree}'],cwd=P2,capture_output=True,text=True).stdout.strip(); A=S
    n=len(closure.shard_plan(A,closure.recorded_table())); print('shards',n)
    D=pathlib.Path(tempfile.mkdtemp(dir=HOME)); 
    for k in range(1,n+1): print(' shard',k,run(P2,'',A,{},f'{k}/{n}',D/f's{k}')[0])
    def join(name,mut,tr=tree):
        X=pathlib.Path(tempfile.mkdtemp(dir=HOME)); shutil.copytree(D,X/'i'); mut(X/'i'); f,_=closure.shard_faults(A,tr,X/'i'); print('join',name,'->','REFUSED' if f else 'joined',(f or [''])[0][:110])
    one=lambda i:sorted(p for p in (i/'s1').glob('*.json') if 'receipt' not in p.name)[0]
    join('whole',lambda i:0); join('shard missing',lambda i:shutil.rmtree(i/'s1')); join('shard twice',lambda i:shutil.copytree(i/'s1',i/'s9'))
    join('no receipt (killed late)',lambda i:(i/'s1'/closure.SHARD_RECEIPT).unlink()); join('recording emptied',lambda i:one(i).write_text('')); join('recording gone',lambda i:one(i).unlink())
    join('another head',lambda i:0,'0'*40)
    def rerun(i): shutil.rmtree(i/'s1'); print('  re-run alone',run(P2,'',A,{},f'1/{n}',i/'s1')[0])
    join('shard re-run alone',rerun)
    import yaml
