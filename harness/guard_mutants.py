"""The two entities checks of the old-file guard, cut out of tests/entities.py, over mutated workflows."""
import os,re,subprocess,sys,tempfile
from pathlib import Path
os.chdir(sys.argv[1]); sys.path[:0]=['tests','tests/hastub']
import yaml as _yaml
from throwaway_git import *
import throwaway_git as tg
src=Path('tests/entities.py').read_text()
a=src.index('# A checkout with `filter: blob:none` holds'); b=src.index('_NS_JOB = _workflow_job(',a); blk=src[a:b]
gha=re.search(r'^_GHA_RUN = .*$',src,re.M).group(0)
real=Path.read_text
def run(mut):
    got=[]
    class R:
        @staticmethod
        def check(n,ok,d=''): got.append(bool(ok))
    def rt(self,*k,**w):
        t=real(self,*k,**w); return mut(self.name,t)
    Path.read_text=rt
    try:
        ns={n:getattr(tg,n) for n in dir(tg) if not n.startswith('__')}
        ns.update(Path=Path,_yaml=_yaml,re=re,os=os,subprocess=subprocess,tempfile=tempfile,R=R,_TESTS_YML=mut('tests.yml',real(Path('.github/workflows/tests.yml'))))
        exec(gha,ns); exec(blk,ns)
    except Exception as e: got.append(False); got.append(type(e).__name__)
    finally: Path.read_text=real
    return got
def one(f,x,y,c=1):
    def m(n,t):
        if n!=f: return t
        assert x in t,(f,x); return t.replace(x,y,c)
    return m
last='      - name: Fail if an old file could not be fetched\n'
M={'control':lambda n,t:t,
 'one job loses its last step':lambda n,t: t if n!='pr-contract.yml' else t[:t.index(last)],
 'last step skipped after a failure':one('ci.yml',last+'        if: ${{ !cancelled() }}\n',last),
 'recording dropped in closures':lambda n,t: t if n!='tests.yml' else t[:t.rindex('      - name: Record what git does')]+t[t.rindex('      - name: Record what git does'):].replace('git config --global trace2','true trace2',1),
 'a filter on fast':lambda n,t: t if n!='tests.yml' else t.replace('          fetch-depth: 0\n','          fetch-depth: 0\n          filter: blob:none\n',1),
 'pipefail dropped':one('tests.yml','          set -o pipefail  # a diff git could not write must not get the hash of an empty one\n',''),
 'lost fetches ignored everywhere':lambda n,t:t.replace('($lost | length == 0)','true'),
 'a missing record passes everywhere':lambda n,t:t.replace('          test -s "$RUNNER_TEMP/git-events.jsonl"  # no record is no proof\n','          test -s "$RUNNER_TEMP/git-events.jsonl" || exit 0\n'),
 'a killed fetch counted as well everywhere':lambda n,t:t.replace('($asked - $ok)','([.[] | select(.event=="exit" and .code!=0) | .sid] - $ok)')}
for k,m in M.items(): r=run(m); print(k,'->','green' if all(x is True for x in r) else 'RED',r)
