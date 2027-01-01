"""recount.py <plan checkout> <round 1 checkout>"""
import csv,json,collections,sys
q='dev/audit/rounds/round13/PLAN/'
rd=lambda b:{x['id']:x for x in csv.DictReader(open(b+q+'source/TABLE.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE)}
T=rd(sys.argv[1]+'/');U=rd(sys.argv[2]+'/')
print(len(T),len(U),'gone',{i:U[i] for i in U.keys()-T.keys()},'new',T.keys()-U.keys())
print('changed besides issue',[ (i,U[i],T[i]) for i in T if i in U and any(T[i][k]!=U[i][k] for k in('severity','kind','class'))][:10], 'no issue',[i for i in T if not T[i]['issue'].strip()][:10])
print(collections.Counter((x['kind'],x['severity']) for x in T.values()))
R=json.load(open(sys.argv[1]+'/'+q+'REGISTER.json')); V=R['verdicts']; print(R['round'],len(V)); print(json.dumps(V)[:500])
L=V if isinstance(V,list) else [dict(id=k,**v) for k,v in V.items()]
key=[k for k in L[0] if 'id' in k or 'finding' in k][0]
print(collections.Counter(x['verdict'] for x in L))
P=json.load(open(sys.argv[1]+'/'+q+'PLAN.json')); t=P['triage']
print(type(t),len(t),json.dumps(t)[:600])
g=[i for z in P['groups'] for i in z['findings']];print('groups',len(g),len(set(g)))
print('T not in groups',sorted(T.keys()-set(g)),'extra',sorted(set(g)-T.keys()))
tr={(x.get('id') or x.get('finding')):x for x in t} if isinstance(t,list) else t
print('triage vs T',len(T.keys()-tr.keys()),len(tr.keys()-T.keys()))
print(collections.Counter(json.dumps(x.get('decision',x.get('verdict'))) for x in tr.values()),'no reason',[k for k,x in tr.items() if not x.get('reason')][:5])
for i in('D2-s2-01','D5-s3-01','D7-s3-06','D5-s3-34'):print(i,tr.get(i),[x for x in L if x[key]==i])
iss={x['group']:x['issues'] for x in P['groups']}
# product medium
E={x['group']:x for x in P['groups']}
ros=json.load(open(sys.argv[1]+'/'+q+'roster/wave-r13-groups.json'))['groups']
rr={x.get('group'):x for x in ros}
print('roster',len(ros),'missing',E.keys()-rr.keys())
mv={x['group']:x for x in P['moves']}
F=('zone_physics.py','valve_store.py','sysid.py','optimizer.py','thermal_model.py')
five=[x for x in E if any(f.rsplit('/',1)[-1] in F for f in E[x]['files'])]
print('five',len(five),'missing rule in brief',[x for x in five if 'duplication_copies' not in rr[x]['brief']],'missing fitness',[x for x in five if not rr[x].get('fitness')])
print('moves with fitness',sum('fitness' in m for m in mv.values()),'roster with fitness',sum('fitness' in m for m in ros),'differ',[x for x in mv if mv[x].get('fitness')!=rr[x].get('fitness')], 'dS',round(sum(m['dS'] for m in mv.values()),3))
print('not named in brief',[x['group'] for x in ros if x.get('fitness') and 'Checks of this group' not in x['brief']])
d=[x for x in rr if x in E and (set(rr[x]['after'])!=set(E[x]['after']) or rr[x]['files']!=E[x]['files'])];print('roster edge/file mismatch',d)
