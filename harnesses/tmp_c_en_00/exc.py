"""For every en.json exceptions.<key>.message in the chunk: find the raise site(s) in
production that pass translation_key=<key>, and compare the code's own English literal
(the condition the code states) with en.json after normalising placeholders.
Prints one line per key: key, sites, verdict(match|diff|nosite)."""
import json,re,sys,glob,ast
P='custom_components/heatpump_optimizer/'
en=json.load(open(P+'translations/en.json'))['exceptions']
keys=sys.argv[1:] or list(en)
src={f:open(f).read() for f in glob.glob(P+'*.py')}
def norm(s): 
    s=re.sub(r'\{[^}]*\}','{}',s); s=re.sub(r'%[-\d.]*[sdfgr]','{}',s); s=s.replace('{!r}','{}')
    return re.sub(r'[\s"\'.]+',' ',s).strip().lower()
for k in keys:
    msg=en[k]['message']; sites=[]
    for f,t in src.items():
        for m in re.finditer(r'translation_key\s*=\s*["\']%s["\']'%re.escape(k),t):
            sites.append((f,t[:m.start()].count('\n')+1))
    if not sites:
        # indirect: key string anywhere
        ind=[(f,t[:m.start()].count('\n')+1) for f,t in src.items() for m in re.finditer(r'["\']%s["\']'%re.escape(k),t)]
        print(k,'INDIRECT' if ind else 'NOSITE',ind[:2]); continue
    # take ~25 lines before site and gather string literals
    f,l=sites[0]; lines=src[f].splitlines()[max(0,l-25):l]
    blob=''.join(re.findall(r'f?"((?:[^"\\]|\\.)*)"', '\n'.join(lines)))
    ok=norm(msg)[:60] in norm(blob) or norm(msg)[-50:] in norm(blob)
    print(k,'match' if ok else 'diff',f.split('/')[-1]+':'+str(l))
