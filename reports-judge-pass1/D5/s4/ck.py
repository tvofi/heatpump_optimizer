"""usage: ck.py NN  -- checks out/pNN.jsonl against pk/pNN.txt: every unit rowed, every anchor matches comment-free code"""
import sys,json,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import strip
w=os.path.dirname(os.path.abspath(__file__))+'/'; nn=sys.argv[1]; want={};f=None
for l in open(f'{w}pk/p{nn}.txt',encoding='utf8'):
    if l.startswith('=== '): f=l[4:].strip()
    else: a=l.split('\t'); want[(f,a[0])]=int(a[1])
got={};bad=[]
for k,l in enumerate(open(f'{w}out/p{nn}.jsonl',encoding='utf8'),1):
    if not l.strip(): continue
    try:
        r=json.loads(l); key=(r['file'],r['id'])
        if key not in want: bad.append(f'line {k}: unknown unit {key}'); continue
        got[key]=r
        if r['v'] not in ('true','false','unverifiable','no-claim'): bad.append(f'{key}: v')
        if r['v']=='false' and not r.get('truth'): bad.append(f'{key}: false needs truth')
        if r['v']=='unverifiable' and not r.get('truth'): bad.append(f'{key}: unverifiable needs the obstacle in truth')
        if r['v'] in('true','false') and not r.get('a'): bad.append(f'{key}: needs anchors')
        for a in r.get('a',[]):
            af,rx=a if isinstance(a,list) else (r['file'],a)
            af={'const':'custom_components/heatpump_optimizer/const.py'}.get(af,af)
            n=len(re.findall(rx,strip.code(w+'base/'+af),re.S))
            if n==0: bad.append(f'{key}: anchor matches nothing in code: {rx!r}')
            elif n>12: bad.append(f'{key}: anchor too generic ({n} hits): {rx!r}')
    except Exception as e: bad.append(f'line {k}: {type(e).__name__} {e}')
miss=[k for k in want if k not in got]
print(f'units={len(want)} rowed={len(got)} missing={len(miss)} bad={len(bad)}')
for m in miss[:15]: print('MISSING',m,want[m])
for b in bad[:40]: print('BAD',b)
