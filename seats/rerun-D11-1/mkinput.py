import json,os
H=os.environ['HOME']
d=json.load(open(H+'/FINDINGS.json')); d=d['findings'] if isinstance(d,dict) else d
S1='PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/'
S2='python3 dev/audit/rounds/round13/D11/s2/'
P2='PYTHONPATH=tests/hastub '+S2
R='--repo $HOME/work/repo'
J={'D11-s1-01':(S1+'cycle_payload.py',None,'doubled_accepted'),
'D11-s1-02':(S1+'hand_only.py',None,'hand_only'),
'D11-s1-03':(S1+'verdicts.py --with-controls',S1+'verdicts.py --with-case','accepted_and_green'),
'D11-s1-04':(S1+'classify.py',None,'uncovered_judging'),
'D11-s2-03':(S2+'divergence.py '+R,S2+'divergence.py '+R+' --perturb','diverging'),
'D11-s2-06':(S2+'divergence.py '+R,None,None),
'D11-s2-07':(S2+'retired_path.py',S2+'retired_path.py --perturb','dead_paths'),
'D11-s2-08':(P2+'staleness.py '+R,P2+'staleness.py '+R+' --perturb','critical_unpublished'),
'D11-s2-09':(S2+'roster_files.py',S2+'roster_files.py --perturb','silent_dead_files'),
'D11-s2-10':(P2+'staleness.py '+R,P2+'staleness.py '+R+' --perturb','decisions_lapsed_in_force')}
for x in d:
    if x['id'] in J:
        r,p,m=J[x['id']]; j={'run':r,'tolerance':x['evidence'].get('tolerance','exact')}
        if p: j['perturb']=p
        if m: j['metric']=m
        n=x.get('null_control') or x['evidence'].get('null_control')
        if n: j['null']=n['command']
        x['judge_batch']=j
json.dump(d,open(H+'/rerun-D11-1/INPUT.json','w'),indent=1)
json.dump([x for x in d if x['id'] in ('D11-s1-01','D11-s1-02','D11-s1-03')],open(H+'/work/d11a.json','w'))
json.dump([x for x in d if x['id'] in J and '-s2-' in x['id']],open(H+'/work/d11b.json','w'))
