"""v05b_other_readers.py (D11-s3-05). METRIC: of the non-entities readers of the seven workflow files (the CI self-test steps whose trace opened one,
harness_headers.py, policy_lint.mjs, check-wave-script.mjs), those whose exit status differs between the unedited tree and the tree with all nine jobs emptied.
RUN: $HOME/venv-ci/bin/python3 v05b_other_readers.py CLONE"""
from common import *
import inventory as inv, jobs as J, v05_nine as N
c=sys.argv[1]; S=inv.governance_steps()
C={i:['bash','-e','-o','pipefail','-c',S[i][0]] for i in ('ci-prelude','dev-controls','selftest-absorb','selftest-scope','selftest-scope-mutants','merge-train') if i in S}
C.update({'harness_headers':['env','PYTHONPATH=tests/hastub','python3','tests/harness_headers.py'],'policy_lint':['node','tools/policy/policy_lint.mjs'],'check-wave-script':['node','tools/policy/check-wave-script.mjs']})
n=0
for k,a in C.items():
    r=[]
    for arm in ('base','jobs'):
        reset(c)
        if arm=='jobs': N.empty(c)
        q=sbx(c,1500,*a); r.append((q.returncode,(q.stdout+q.stderr).strip()[-160:]))
    n+=r[0][0]!=r[1][0]; print(k,'base rc',r[0][0],'emptied rc',r[1][0],'' if r[0][0]==r[1][0]==0 else r,flush=True)
print(f'RESULT other_readers_that_notice={n} of {len(C)}'); tail()
