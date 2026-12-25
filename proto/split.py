import json,subprocess,os,hashlib,re
from collections import OrderedDict
R=os.environ.get('REPO','.');C='custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js'
os.makedirs('cache',exist_ok=True)
def card(sha):
    p=f'cache/{sha}.js'
    if not os.path.exists(p): open(p,'wb').write(subprocess.check_output(['git','-C',R,'show',f'{sha}:{C}']))
    return p
def graph(p):
    j=p+'.json'
    if not os.path.exists(j): subprocess.check_call(['node','--expose-internals','graph.cjs',p,j],stdout=subprocess.DEVNULL)
    return json.load(open(j))
base=json.load(open('g.json'))
def owners(cuts):
    own={n:r['i'] for r in base for n in r['names']};st=[(own[n] if n!='^' else 0,m) for m,n in (l.split() for l in open(cuts))]
    o={};k=0
    for r in base:
        while k+1<len(st) and st[k+1][0]<=r['i']:k+=1
        for n in r['names']:o[n]=st[k][1]
    return o,[m for _,m in st]
def segs(p,o,first='identity'):
    """[(from,to,module)] over a card file: a statement goes to the owner of its name, an unknown one stays with the one above"""
    cur=first;out=[]
    for r in graph(p):
        m=next((o[n] for n in r['names'] if n in o),None)
        if not r['names'] and r['start']>3000: 
            m=cur if cur!='editor' else 'register'
        cur=m or cur;out.append((r['from'],r['to'],cur))
    return out
