import pickle,collections,statistics,datetime as d,re
rows,comms,claims,NOW=pickle.load(open('rows.pkl','rb'))
def cat(r):
    if r['ck']=='withdrawn': return 'claim-withdrawn'
    if r['ck'] in ('seeded','local'): return 'preclaimed'
    if not r['claim']:
        if r['first'] or r['result']: return 'noclaim-but-ran'
        return 'never-claimed-removed' if r['removed'] else 'never-claimed-open'
    if r['done'] or r['refs']: return 'finished'
    if not r['first']: return 'claimed-nosign'
    return 'claimed-unfinished'
def t(x): return d.datetime.fromtimestamp(x,d.UTC).strftime('%d %H:%M') if x else '-'
ls=[l.split('\t')[1].strip() for l in open('ls.txt')]
def near(r): 
    k=r['name']; k2=re.sub(r'^(ciproxy|pins|fix|review|pre)-','',k)
    return [x[11:] for x in ls if (k2 in x) and not x.startswith('refs/heads/claim')][:5]
import hashlib
def nb(r):
    b=r['brief']
    for s in (r['T'][4:],r['name']): b=b.replace(s,'N')
    return hashlib.sha1(re.sub(r'\s+',' ',b).encode()).hexdigest()
