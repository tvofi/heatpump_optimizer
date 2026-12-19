# map tools/audit/seat scripts -> governance.yml instrument-self-tests step ids whose run body names them
import yaml,sys,re,json,os
wf=yaml.safe_load(open('.github/workflows/governance.yml'))
ids=set(open(sys.argv[1]).read().split())
job=wf['jobs']['instrument-self-tests']
steps={}
for s in job['steps']:
    sid=s.get('id'); run=s.get('run','') or ''
    steps.setdefault(sid or s.get('name'),'')
    steps[sid or s.get('name')]+=run+"\n"+json.dumps(s.get('env',{}))
out={}
for p in open(sys.argv[2]).read().split():
    base=os.path.basename(p)
    hit=[sid for sid,run in steps.items() if re.search(r'(?<![\w/])(tools/audit/seat/)?'+re.escape(base)+r'(?![\w.])',run) and p in run or ('seat/'+base) in run]
    hit2=[h for h in hit if h in ids]
    out[p]={'steps':hit,'gated':hit2}
json.dump(out,open(sys.argv[3],'w'),indent=0)
print(sum(1 for v in out.values() if v['steps']),'paths named by some step')
