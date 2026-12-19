import json,sys
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
d=json.load(sys.stdin)
p=SP+'/tmp-c4/findings_draft.json'
try: a=json.load(open(p))
except FileNotFoundError: a={}
a[d['owning_seam']]=d
json.dump(a,open(p,'w'),indent=1); print(len(a))
