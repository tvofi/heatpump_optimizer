import json,re,sys
from collections import Counter
S=sys.argv[1]
rows=json.load(open(S+'/tmp_c_de_00/map.json'))
ids=set(l.split('\t')[0] for l in open(S+'/ledger/c_de_00'))
U_EN=[('min',r'min(?:ute)?s?\b'),('h',r'(?:h|hours?|hrs?)\b'),('d',r'days?\b'),('s',r'(?:s|sec|seconds?)\b'),('wk',r'weeks?\b'),('C',r'°\s?C'),('K',r'K\b'),('kWh',r'kWh'),('kW',r'kW\b'),('W',r'W\b'),('pct',r'%'),('cents',r'(?:cents?|ct)\b'),('L',r'(?:L|l|litres?|liters?)\b'),('mo',r'months?\b'),('yr',r'years?\b')]
U_DE=[('min',r'Min(?:\.|uten?)?\b|min\b'),('h',r'(?:h|Std\.?|Stunden?)\b'),('d',r'Tage?n?\b'),('s',r'(?:s|Sek\.?|Sekunden?)\b'),('wk',r'Wochen?\b'),('C',r'°\s?C'),('K',r'K\b'),('kWh',r'kWh'),('kW',r'kW\b'),('W',r'W\b'),('pct',r'%|Prozent'),('cents',r'(?:Cent|ct)\b'),('L',r'(?:L|l|Liter)\b'),('mo',r'Monate?n?\b'),('yr',r'Jahre?n?\b')]
def pairs(t,U,de):
    if de:
        t=re.sub(r'(?<=\d)\.(?=\d{3}\b)','',t); t=re.sub(r'(?<=\d),(?=\d)','.',t)
    else: t=re.sub(r'(?<=\d),(?=\d{3}\b)','',t)
    c=Counter()
    for mm in re.finditer(r'(\d+(?:\.\d+)?)\s*(?:[-–]\s*\d+(?:\.\d+)?\s*)?',t):
        rest=t[mm.end():mm.end()+12]
        for name,rx in U:
            if re.match(rx,rest): c[(mm.group(1),name)]+=1; break
    return c
done=set();n=0
for r in rows:
    if r['uid'] not in ids or r['kp'] in done: continue
    done.add(r['kp'])
    a=pairs(r['deleaf'],U_DE,1); b=pairs(r['en'],U_EN,0)
    if a!=b:
        n+=1; print('##',r['kp'],'de-en',dict(a-b),'en-de',dict(b-a))
print('diff',n)
