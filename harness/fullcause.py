"""Which single file forced MODE: FULL on a pull-request head, and what the head would have selected without it."""
import json,sys,os,subprocess,collections,glob
R=sys.argv[1]; os.chdir(R); sys.path[:0]=[R+'/tests']; import closure
g=lambda *a: subprocess.run(['git',*a],capture_output=True,text=True).stdout
sec={}
for f in glob.glob('tests/closures_recorded/**/*.json',recursive=True): sec[os.path.relpath(f,'tests/closures_recorded')[:-5]]=float(json.load(open(f)).get('seconds') or 0)
rows=[x for x in json.load(open(sys.argv[2])) if x['event']=='pull_request' and x['scope']=='full']
OUT={}; T=sum(sec.values()); c=collections.Counter(); left=collections.defaultdict(list)
when={r['id']:r['created_at'] for r in json.load(open(os.path.dirname(sys.argv[2])+'/ci.yml.json'))}
for x in rows:
    tip=g('rev-list','-1','--first-parent','--before='+when[x['id']],'origin/main').strip(); b=g('merge-base',tip,x['head']).strip()
    files=[f for f in g('diff','--name-only',b,x['head']).split('\n') if f]
    gate=[f for f in files if closure.is_gate_file(f) and f!='tests/closures.json']
    k='only the self-test table' if gate==['tools/ci/selftest_closures.json'] else 'other gate files' if gate else 'unmapped file'
    c[k]+=1
    if gate==['tools/ci/selftest_closures.json']:
        rest=[f for f in files if f not in gate]; base=json.loads(g('show',b+':tests/closures.json') or '{}').get('closures')
        p=closure.select(rest,base) if rest else dict(run=[],mode='scoped'); OUT[x['id']]=p['run'] if p['mode']!='full' else None; left[k].append(sum(sec.get(s,0) for s in p['run'])/T)
print('full heads',len(rows),dict(c)); v=sorted(left['only the self-test table']); print('work left there without the forcing: mean %.2f, none at all in %d of %d'%(sum(v)/max(1,len(v)),sum(a==0 for a in v),len(v)))

json.dump(OUT,open(os.path.dirname(sys.argv[2])+'/tableonly.json','w'))
