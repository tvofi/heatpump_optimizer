import json,re,sys
from collections import Counter
S=sys.argv[1]
rows=json.load(open(S+'/tmp_c_de_00/map.json'))
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_de_00')]
m={r['uid']:r for r in rows}
def nums_de(t):
    t=re.sub(r'(?<=\d)\.(?=\d{3}\b)','',t)  # 1.000 -> 1000
    t=re.sub(r'(?<=\d),(?=\d)','.',t)
    return Counter(re.findall(r'\d+(?:\.\d+)?',t))
def nums_en(t):
    t=re.sub(r'(?<=\d),(?=\d{3}\b)','',t)
    return Counter(re.findall(r'\d+(?:\.\d+)?',t))
kps=[]; 
for i in ids:
    if m[i]['kp'] not in kps: kps.append(m[i]['kp'])
bad=0
for kp in kps:
    r=next(x for x in rows if x['kp']==kp)
    a,b=nums_de(r['deleaf']),nums_en(r['en'])
    if a!=b:
        bad+=1; print('##',kp,'de-en',dict(a-b),'en-de',dict(b-a))
print('leaves',len(kps),'diff',bad)
