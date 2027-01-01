"""v01_rosters.py (D11-s3-01). METRIC: of the 5 live rosters, those whose own planted broken `after` edge (one unique name per
file) is named in the output of ANY of three CI commands: brief_lint (no arguments), check-wave-script, policy_lint.
RUN: $HOME/venv-ci/bin/python3 v01_rosters.py   NULL: the five files named on the command line: all 5 named. EXPECTED 0 and 5."""
import json, glob, tempfile, concurrent.futures as cf
from common import *
d=tempfile.mkdtemp(); c=d+'/c'; subprocess.run(['git','clone','-q','--shared',R,c],check=True); subprocess.run(['git','checkout','-q','-B','main',subprocess.run(['git','rev-parse','HEAD'],cwd=R,capture_output=True,text=True).stdout.strip()],cwd=c,check=True)
fs=sorted(glob.glob(c+'/dev/programme/rosters/wave-*-groups.json')); marks={}
for i,f in enumerate(fs):
    j=json.load(open(f)); m=f'ZZ-PLANT-{i}'; j['groups'][0]['after']=[m]; marks[m]=os.path.basename(f); open(f,'w').write(json.dumps(j,indent=1,ensure_ascii=False)+'\n')
E={k:v for k,v in ENV.items() if 'TOKEN' not in k}
run=lambda *a: subprocess.run(['node',*a],cwd=c,capture_output=True,text=True,env=E)
J={'brief_lint':['tools/policy/brief_lint.mjs'],'check-wave-script':['tools/policy/check-wave-script.mjs'],'policy_lint':['tools/policy/policy_lint.mjs'],'NULL named':['tools/policy/brief_lint.mjs',*[os.path.relpath(f,c) for f in fs]]}
seen=set()
with cf.ThreadPoolExecutor(4) as x:
    for k,r in zip(J,x.map(lambda a:run(*a),J.values())):
        s={marks[m] for m in marks if m in r.stdout+r.stderr}; print(k,'rc',r.returncode,'names',len(s),'of',len(fs)); seen|=s if k!='NULL named' else set()
print(f'RESULT rosters_checked_by_ci={len(seen)} count'); tail()
