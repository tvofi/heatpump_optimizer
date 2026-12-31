"""How much of each head's selected test work had byte-equal inputs at an earlier head of the same branch that ran whole.

For each graded pull-request run: the scripts closure.select() picks over the head's diff to main, weighed by recorded seconds,
against those picked over the diff from the newest earlier graded head of the same branch. Table: the current main's."""
import json,os,sys,subprocess,math,glob
R=sys.argv[1]; os.chdir(R); sys.path[:0]=[R+'/tests',R+'/tools/ci']
import closure
H=os.path.dirname(os.path.abspath(sys.argv[0])) if os.path.isabs(sys.argv[0]) else os.getcwd()
g=lambda *a: subprocess.run(['git',*a],capture_output=True,text=True).stdout
sec={}
for f in glob.glob('tests/closures_recorded/**/*.json',recursive=True):
    d=json.load(open(f)); sec[os.path.relpath(f,'tests/closures_recorded')[:-5]]=float(d.get('seconds') or 0)
q=lambda v,p:(sorted(v)[max(0,math.ceil(p*len(v))-1)] if v else float('nan'))
S=closure.selectable_scripts(); tot=lambda run: sum(sec.get(s,sec.get(s.split('/')[-1],0)) for s in run)
print('seconds known for',sum(1 for s in S if tot([s])>0),'of',len(S),'sum',round(tot(S)))
rows=[x for x in json.load(open(H+'/rows.json')) if x['event']=='pull_request']
rows.sort(key=lambda x:x['id']); last={}; out=[]
clos=lambda c: json.loads(g('show',c+':tests/closures.json') or '{}').get('closures')
for x in rows:
    p=last.get(x['branch']); last[x['branch']]=x
    if not p or x['scope']=='unknown': continue
    full=tot(S) if x['scope']=='full' else tot(x['sel'][:-1])
    files=[f for f in g('diff','--name-only',p['head'],x['head']).split('\n') if f]
    if not files or not full: continue
    pl=closure.select(files,clos(p['head'])); part=tot(S) if pl['mode']=='full' else tot(pl['run'])
    out.append((min(1,part/full),x['msg'],pl['mode'],pl['reason'][:60],len(files)))
print('heads with an earlier graded head',len(out),'of',len(rows))
v=[o[0] for o in out]
print('share of the work still to run: p20 %.2f p50 %.2f p80 %.2f mean %.2f; under half: %.0f %%'%(q(v,.2),q(v,.5),q(v,.8),sum(v)/len(v),100*sum(a<.5 for a in v)/len(v)))
b=[o[0] for o in out if o[1].startswith('ci: ') and 'merge' not in o[1]]; print('of bot heads',len(b),'mean %.2f'%(sum(b)/max(1,len(b))))
m=[o[0] for o in out if 'merge' in o[1].lower()]; print('of merges of main',len(m),'mean %.2f'%(sum(m)/max(1,len(m))))
json.dump(out,open(H+'/carry.json','w'))
