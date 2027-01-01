import json,os
H=os.environ['HOME'];d=json.load(open(H+'/FINDINGS.json'))
env='PYTHONPATH=tests/hastub REPO=/home/user/heatpump_optimizer'
R='python3 dev/audit/rounds/round13/D5/s1/'
for f in d:
    n=f['id'].split('-')[-1];k=int(n);j={'tolerance':f['evidence']['tolerance']}
    def c(s): return f'{env} {R}{s}'
    if k==1: j.update(run=c('reader_paths.py'),metric='reader_troubles')
    elif k==52: j.update(run=c('mech.py'),metric='long_sentence_units',perturb=c('mech.py --perturb'))
    elif k in (53,54):
        a='custom_components/heatpump_optimizer/optimizer.py';b='tools/plan/replan.py'
        p,q=(a,b) if k==53 else (b,a)
        j.update(run=c('concise.py'),metric='c3_fail' if k==53 else 'c4_fail',perturb=c('concise.py --perturb '+p),null=c('concise.py --perturb '+q))
    else:
        o=f'{k+1 if k<51 else 2:02d}'
        j.update(run=c('truth.py'),metric=f'finding_{n}',perturb=c(f'truth.py --perturb-finding {n}'),null=c(f'truth.py --perturb-finding {o}'))
    f['judge_batch']=j
json.dump(d,open(H+'/rerun-D5-1/INPUT.json','w'),indent=1)
mid=[f for f in d if 2<=int(f['id'].split('-')[-1])<=51]
sh=[[f for f in d if int(f['id'].split('-')[-1]) in (1,52,53,54)]]+[mid[i:i+10] for i in range(0,50,10)]
for i,s in enumerate(sh): json.dump(s,open(H+f'/rerun-D5-1/shard{i}.json','w'))
