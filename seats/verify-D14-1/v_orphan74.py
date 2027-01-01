#!/usr/bin/env python3
"""Finding D14-s1-74. The REAL predicate (r12_d14_gh_inputs.collect_orphaned_handoff) driven offline over five hand-made topics; no network, no GitHub.
Metric: topics it calls orphaned, by reason. Shows whether the predicate discriminates (the finder's own --null/--perturb feed the verdict as input and never call it).
Run (repo root): python3 $HOME/verify-D14-1/v_orphan74.py"""
import sys,os,importlib.util
from unittest import mock
from datetime import datetime,timezone
sys.path[:0]=[os.getcwd()+'/dev/audit/harnesses',os.getcwd()+'/tools/audit/seat']
s=importlib.util.spec_from_file_location('r12','dev/audit/harnesses/r12_d14_gh_inputs.py');m=importlib.util.module_from_spec(s);sys.modules['r12']=m;s.loader.exec_module(m)
U=datetime(2026,12,31,19,15,35,tzinfo=timezone.utc)
# topic: (has body, commit time, landed reason, closed PR?)
T={'r13-alpha-p1':(1,'2026-12-29T10:00:00+00:00',None,0),'r13-beta-p1':(1,'2026-12-29T10:00:00+00:00','ancestor',0),
'r13-gamma-p1':(0,'2026-12-29T10:00:00+00:00',None,0),'r13-delta-p1':(1,'2026-12-31T18:30:00+00:00',None,0),'r13-eps-p1':(1,'2026-12-29T10:00:00+00:00',None,1)}
sha={t:f'{i+1:040x}' for i,t in enumerate(T)}; MAIN='f'*40
class Git:
    pair=staticmethod(lambda *a:(0,''))
    def call(s,*a):
        if a[0]=='ls-remote':
            o=f'{MAIN}\trefs/heads/main\n'
            for t,v in T.items():
                o+=f'{sha[t]}\trefs/heads/handoff/{t}\n'+(f'{"e"*40}\trefs/heads/handoff-body/{t}\n' if v[0] else '')
            return 0,o,''
        if a[0]=='show': return 0,[v[1] for t,v in T.items() if sha[t]==a[-1]][0],''
        return 1,'',''
    def fetch_missing(s,x): return set()
    def commit_exists(s,x): return True
class Gh:
    def get_list(s,p):
        for t,v in T.items():
            if v[3] and p.endswith(f'fix/{t}'): return [{'number':1,'state':'closed','merged_at':None,'closed_at':'2026-12-30T00:00:00Z'}],None
        return [],None
def landed(g,main,t,h): return [v[2] for k,v in T.items() if sha[k]==t][0]
def go(label):
    with mock.patch.object(m.ledger,'landed',landed): r,e=m.collect_orphaned_handoff(Gh(),Git(),'o/r',U)
    print(f"RESULT {label}_orphaned={r['orphaned_count']} of {r['universe']}",r['reason_counts'],e)
go('mixed'); T['r13-alpha-p1']=(1,'2026-12-29T10:00:00+00:00','ancestor',0); go('null_alpha_landed')
T['r13-alpha-p1']=(1,'2026-12-29T10:00:00+00:00',None,0); T['r13-gamma-p1']=(1,)+T['r13-gamma-p1'][1:]; go('perturb_gamma_gets_body')
