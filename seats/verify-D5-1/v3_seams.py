"""V3 (verify-D5-1): runs every finding's seam_rule as written; metric: rows it returns, against the finding's value.
Run (root of a copy of the baseline tree): REPO=<git checkout> python3 <this> FINDINGS.json"""
import json,subprocess,sys,os,re
from concurrent.futures import ThreadPoolExecutor as T
def go(x):
    c=x['seam_rule'].replace('<git checkout>',os.environ['REPO']).split(', the rows')[0]
    r=subprocess.run(c,shell=True,capture_output=True,text=True); o=r.stdout.strip().split('\n') if r.stdout.strip() else []
    return f"RESULT seam_{x['id'][-2:]}={len(o)} rows; finding value={x['evidence']['value']}; rc={r.returncode}"
with T(4) as p: print('\n'.join(p.map(go,json.load(open(sys.argv[1])))))
