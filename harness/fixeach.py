import sys,subprocess,re
sys.path[:0]=['dev/audit/rounds/round12/D6/s7','tools/audit']; import probes
H='dev/audit/rounds/round12/D6/s7/false_claims.py'
def n(*a): 
    m=re.search(r'false_total=(\d+)',subprocess.run(['python3',H,*a],capture_output=True,text=True).stdout); return int(m[1]) if m else None
b={}
for p in probes.PROBES:
    if p.get('control'): continue
    d=p['doc']; b.setdefault(d,n('--file',d)); print('RESULT',d,p['id'],'base',b[d],'fix',n('--file',d,'--fix',p['id']),flush=True)
