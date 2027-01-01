"""v05_entities.py (D11-s3-05, and the gate-script reach of -03 and -04). METRIC: FAIL lines tests/entities.py adds over its unedited run when
ARM is applied to the tree at once: base | jobs (the nine jobs emptied together) | progs (every blind self-test entry returning at once, plus the 40
sampled refusals emptied). No new line clears every member. RUN: $HOME/venv-ci/bin/python3 v05_entities.py CLONE ARM OUT.json ; about 30 min each."""
import json, time
from common import *
c,arm,out=sys.argv[1:4]; reset(c)
NINE=['dependabot-automerge.yml:arm','dependency-graph.yml:check','dependency-graph.yml:submit','governance.yml:wave-script','ha-typing-bump.yml:check','hassfest.yml:hassfest','kernel-points.yml:kernel-points','nightly.yml:nightly-gate','nightly.yml:nightly-gate-record']
if arm=='jobs':
    import jobs as J
    for f in sorted({n.split(':')[0] for n in NINE}):
        p=f'{c}/.github/workflows/{f}'; s=open(p).read(); open(p,'w').write(J.edit(s,[n.split(':')[1] for n in NINE if n.startswith(f+':')],'empty'))
if arm=='progs':
    import inventory as inv; from v03_selftest_skip import skip
    W=os.path.expanduser('~/work/'); E={}
    for l in open(W+'sample40.txt'):
        if l.strip(): p,a,b=l.split(' ')[0].rsplit(':',2); E.setdefault(p,set()).add((int(a),int(b)))
    for p in set(E)|{p for v in json.load(open(W+'blind.json')).values() for p in v}:
        src=inv.read(p); t=src
        for s in sorted((s for s in inv.sites(p) if (s[0],s[1]) in E.get(p,())),reverse=True): m=inv.mutate(t,s); t=m.decode() if isinstance(m,bytes) else m
        if any(p in v for v in json.load(open(W+'blind.json')).values()): t=skip(t,p,'')
        open(f'{c}/{p}','w').write(t)
print('changed',subprocess.run(['git','diff','--stat'],cwd=c,capture_output=True,text=True).stdout[-3000:],flush=True)
t=time.time(); q=sbx(c,7200,'env','PYTHONPATH=tests/hastub','python3','-u','tests/entities.py')
fails=sorted({re.sub(r'\d+','#',l.split('  [')[0].strip()) for l in q.stdout.split('\n') if re.match(r'\s*FAIL',l)})
json.dump(dict(arm=arm,rc=q.returncode,sec=time.time()-t,fails=fails,tail=q.stdout[-400:],raw=[l[:400] for l in q.stdout.split('\n') if re.match(r'\s*FAIL',l)]),open(out,'w'),indent=1)
print('rc',q.returncode,'fails',len(fails),q.stdout[-200:],q.stderr[-300:]); tail()
