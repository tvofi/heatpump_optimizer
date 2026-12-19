import json
P=json.load(open('tmp_da_res/pairs.json'))
plan={int(k):v for k,v in json.load(open('tmp_da_res/plan.json')).items()}
NOCLAIM={4,8,140,11,120,12,13,20,87,25,36,62,27,45,77,29,40,75,50,119,127,129,130,134,150,177,178,183,184,185,189,191,193,199,209,251,117,305}
UNV_EN={65,116,122,265}
UNV_OWN={172,173,174,238,243}
A='custom_components/heatpump_optimizer/'
OWN={
121:(f"grep -n 'start_price\\|cycling_cost=self._effective_cycling_cost' {A}optimizer.py {A}coordinator.py","coordinator.py:6155 cycling_cost=_effective_cycling_cost(); optimizer.py:195-410 start_price priced per planned compressor start in the objective","true",""),
144:(f"grep -n -A15 'def _partload_derate' {A}thermal_model.py","derate is the configured value bounded by min/max electrical power only; no heat-meter input","true",""),
200:(f"grep -n 'not cfg.fault_hold\\|reading.flag and reading.ok' {A}fault_hold.py","fault_hold.py:83 option off clears the latch; :90 any truthy fault reading latches, no blocking/warning split","true",""),
225:(f"grep -n 'prices = prices + self._fee_series' {A}coordinator.py","coordinator.py:7071 an active grid-fee schedule is added to the planning prices","true","code half true (fee added to planning prices); what Tibber's or a sensor's price contains is outside the tree"),
}
plan[136]=('adopt',P[3]['en'][P[3]['i']])
upd={}; stats={'adopt':0,'own':0,'noclaim':0,'unv':0,'keep':0}
for k,o in enumerate(P):
  u=o['uid']
  if k in NOCLAIM: upd[u]=('no-claim','','','-',''); stats['noclaim']+=1
  elif k in OWN: c,r,v,t=OWN[k]; upd[u]=('claim',c,r,v,t); stats['own']+=1
  elif k in UNV_EN:
    e=o['en'][o['i']]; upd[u]=('claim',o['cmd'],o['res'],'unverifiable',(e['truth'] or '')+f" (same as en {e['uid'].split('#')[1]})"); stats['unv']+=1
  elif k in UNV_OWN:
    upd[u]=('claim',o['cmd'],o['res'],'unverifiable','broad capability statement (en row ruled it no-claim); behaviour not traced by deadline'); stats['unv']+=1
  elif plan[k][0]=='adopt':
    e=plan[k][1]; t=((e['truth']+' ') if e['truth'] else '')+f"(same fact as en {e['uid'].split('#')[1]})"
    upd[u]=('claim',e['cmd'],e['res'],e['verdict'],t); stats['adopt']+=1
  elif plan[k][0]=='keep': stats['keep']+=1
  else: raise SystemExit(f'unhandled {k}')
print(stats)
from collections import Counter; vc=Counter()
for c in ['c_da_00','c_da_01']:
  fn=f'ledger/rows_{c}.tsv'; out=[]
  for l in open(fn).read().splitlines():
    r=l.split('\t'); assert len(r)==7
    if r[5]=='unverifiable' and r[0] in upd:
      kind,cmd,res,v,t=upd[r[0]]
      for x in (cmd,res,t): assert '\t' not in x and '\n' not in x
      r=[r[0],r[1],kind,cmd,res,v,t]; vc[v]+=1
    out.append('\t'.join(r))
  open(fn,'w').write('\n'.join(out)+'\n')
print(vc)
