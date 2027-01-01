"""V1 table: reported value vs the finder's harness re-run (base, --perturb) per document finding.
run: python3 tabulate_v1.py   (after rerun_all.sh $HOME/work/v1)"""
import json,os,re
H=os.environ['HOME'];bad=0;t={}
g=lambda s,k:(re.findall(r'RESULT '+k+r'=([\d.]+)',s) or ['?'])[-1]
for x in json.load(open(H+'/FINDINGS.json')):
  p=H+f"/work/v1/{x['id']}"
  if not os.path.exists(p+'.base'): continue
  b,q=open(p+'.base').read(),open(p+'.pert').read()
  v,pv,u=g(b,'contradicted_in_file'),g(q,'contradicted_in_file'),g(b,'undecided_checks')
  t[x['id']]=dict(reported=x['evidence']['value'],base=v,perturbed=pv,undecided=u,load1=g(b,'load1'),thread_factor=g(b,'thread_factor'))
  if v!=str(x['evidence']['value']) or pv!='0' or u!='0':
    bad+=1; print(x['id'],t[x['id']]); print('\n'.join(l[:420] for l in b.split('\n') if 'MISMATCH' in l))
json.dump(t,open(H+'/verify-D6-6/v1_table.json','w'),indent=1)
print(len(t),'documents,',bad,'deviating')
