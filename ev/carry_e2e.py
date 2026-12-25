"""End to end: coverage_lines over a throwaway origin/main. Usage: e2e.py <round_metrics.py dir>"""
import sys,json,subprocess,tempfile
from pathlib import Path
sys.path[:0]=[sys.argv[1],'tests']
import round_metrics as m
from throwaway_git import throwaway_git_init
with tempfile.TemporaryDirectory() as td:
    r=Path(td)/'r'; r.mkdir(); env=throwaway_git_init(r,'-q','-b','main')
    sh=lambda *a:subprocess.run(['git',*a],cwd=r,env=env,check=True,capture_output=True,text=True).stdout.strip()
    def commit(fs):
        for f,t in fs.items(): (r/f).parent.mkdir(parents=True,exist_ok=True); (r/f).write_text(t)
        sh('add','-A'); sh('commit','-q','-m','c'); sh('update-ref','refs/remotes/origin/main','HEAD'); return sh('rev-parse','HEAD')
    old=commit({'dev/audit/config/rotation.json':json.dumps({'D1':{'steps':['M1']}}),'tests/closures.json':'{"closures":{}}','src/same.py':'1','src/moved.py':'1'})
    base=commit({'src/moved.py':'2'})
    rd='dev/audit/rounds/round2/'
    for item in ['src/same.py','src/moved.py','src/moved.py and src/same.py','src/same.py and src/moved.py.','src/same.py, read with ./src/moved.py','src/same.py (see src/moved.py.)']:
        commit({rd+'reports-B1.json':json.dumps({'missing':[],'reports':{'D1-s1':{'baseline_sha':base,'coverage':[{'step':'D1.M1','examined':0,'universe':1,'not_reached':[item]}]}}}),
                rd+'sweep_coverage.json':json.dumps({'from':old,'whole_scope':[],'steps':{'D1.M1':{'universe':1,'examined':1}}})})
        print(f'{item:45}',m.coverage_lines({'n':2,'repo':r})[1])
