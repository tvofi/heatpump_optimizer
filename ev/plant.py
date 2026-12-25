"""Reviewer's planted cases, driven through the command line in throwaway repositories."""
import subprocess,os,sys,json,tempfile,time,re
from pathlib import Path
W=os.environ['WT']; T=Path(tempfile.mkdtemp())
class Lab:
    n=0
    def __init__(s):
        Lab.n+=1; s.r=T/f'w{Lab.n}'; o=T/f'o{Lab.n}'; s.clk=1700000000; s.refs={}
        subprocess.run(['git','init','-q','--bare',str(o)]); subprocess.run(['git','init','-q','-b','main',str(s.r)])
        s.g('remote','add','origin',str(o)); s.base=s.c('base',{f'f{i}.txt':''.join(f'l{j}\n' for j in range(9)) for i in range(40)})
    def g(s,*a,ok=True):
        s.clk+=10; e={**os.environ,'GIT_AUTHOR_DATE':f'{s.clk} +0000','GIT_COMMITTER_DATE':f'{s.clk} +0000'}
        r=subprocess.run(['git','-c','user.name=t','-c','user.email=t@t',*a],cwd=s.r,capture_output=True,text=True,env=e)
        assert not ok or r.returncode==0,(a,r.stderr); return r.stdout.strip()
    def c(s,m,files):
        for f,t in files.items(): (s.r/f).write_text(t)
        s.g('add','-A'); s.g('commit','-qm',m); return s.g('rev-parse','HEAD')
    def cut(s,n,files,at=None): s.g('checkout','-q','--detach',at or s.base); h=s.c(n,files); s.g('push','-q','origin',f'{h}:refs/heads/handoff/{n}'); return h
    def verdict(s,ref,h,word='merge',extra=''):
        here=s.g('rev-parse','HEAD'); s.g('checkout','-q','--orphan','v'); s.g('rm','-rqf','.'); (s.r/'ev').mkdir(exist_ok=True)
        s.c('v',{'verdict.md':f'Fix review: {word} {h}{extra}\npending-ci: gate\n','ev/HEAD.txt':h+'\n'}); s.g('push','-q','-f','origin',f'HEAD:refs/heads/{ref}'); s.g('checkout','-q','--detach',here); s.g('branch','-qD','v')
    def t(s,cmd,*a,roster=None):
        if cmd!='build':
            p=T/f'r{Lab.n}.json'; p.write_text(json.dumps(roster or {'groups':[]})); a=(*a,'--roster',str(p))
        return subprocess.run([sys.executable,'-I',W+'/tools/audit/seat/batch_build.py',cmd,'--repo',str(s.r),*a],capture_output=True,text=True)
def ln(i,x): return {f'f{i}.txt':''.join((x if j==4 else f'l{j}')+'\n' for j in range(9))}
def show(k,r): print(f'== {k}: rc={r.returncode}\n'+'\n'.join('   '+l[:210] for l in (r.stdout+r.stderr).splitlines() if not l.startswith(('JOIN','LEDGER','SCRIPTS'))))

s=Lab(); a=s.cut('a',ln(0,'A')); b=s.cut('b',ln(1,'B')); s.verdict(f'probe/pre-a-{a[:8]}-local',a); P=str(T/'p.json')
show('null: one reviewed member',s.t('plan','--base',s.base,'--member',a,'--json',P))
show('planted unreviewed in plan',s.t('plan','--base',s.base,'--member',a,'--member',b))
d=json.load(open(P)); d['members'].append({**d['members'][0],'name':'b','sha':b}); Path(P).write_text(json.dumps(d)); s.g('checkout','-q','--detach',s.base)
show('unreviewed smuggled into the plan file: build',s.t('build','--plan',P)); print('   HEAD moved:',s.g('rev-parse','HEAD')!=s.base)
s.g('merge','-q','--no-ff','-m','a',a); s.g('merge','-q','--no-ff','-m','b',b)
show('check, unreviewed listed',s.t('check','--plan',P,'--main',s.base))
show('check, unreviewed joined but not listed',s.t('check','--base',s.base,'--member',a,'--main',s.base))

s=Lab(); a=s.cut('zz',ln(0,'A')); a2=s.cut('zz',ln(0,'A2'),a) if 0 else None
s.verdict(f'probe/pre-zz-{a[:8]}-local',a); s.g('checkout','-q','--detach',a); h2=s.c('r2',ln(1,'BAD')); s.g('push','-q','origin',f'{h2}:refs/heads/handoff/zz')
s.verdict('verdict/77',h2,'blocked',' wrong: x')
ro={'groups':[{'group':'R12-ZZ','after':[],'pr':77,'resume':{'stage':'in-progress','commit':h2,'branch':'handoff/zz'}}]}
show('superseded head: item name merges the old head, PR number blocks the new one',s.t('plan','--base',s.base,roster=ro))

s=Lab(); a=s.cut('owner-batch-builder',ln(0,'A')); s.verdict(f'probe/pre-owner-batch-builder-{a[:8]}-local',a)
show('a head whose own branch is called ...batch...',s.t('plan','--base',s.base))

# a lane cut from the batch, reviewed for its own change, not listed as member
s=Lab(); a=s.cut('a',ln(0,'A')); b=s.cut('b',ln(0,'B')); s.verdict(f'probe/pre-a-{a[:8]}-local',a); s.verdict(f'probe/pre-b-{b[:8]}-local',b)
s.g('checkout','-q','--detach',s.base); s.g('merge','-q','--no-ff','-m','a',a); s.g('merge','-q','--no-ff','-m','b',b,ok=False); (s.r/'f0.txt').write_text('seat wrote this\n'); s.g('add','-A'); s.g('commit','-qm','b by hand')
lane=s.c('lane work',ln(5,'L')); s.verdict(f'probe/pre-lane-{lane[:8]}-local',lane)
show('lane listed',s.t('check','--base',s.base,'--member',a,'--member',b,'--member',lane,'--main',s.base))
show('lane not listed',s.t('check','--base',s.base,'--member',a,'--member',b,'--main',s.base))
