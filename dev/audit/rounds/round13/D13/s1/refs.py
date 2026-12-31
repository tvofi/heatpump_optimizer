"""refs.py -- D13.M1: every verdict file on a numbered verdict ref of the window's merged pull requests.
METRIC: rows of (pull request, ref, commit time, first line) for refs/heads and refs/tags/archive under probe/pre-<N>-*,
probe/rev-<N>-*, verdict/<N>, review/<N>. Fetches the refs into a private bare clone under $TMPDIR (network, git).
RUN: python3 -I dev/audit/rounds/round13/D13/s1/refs.py raw.json vfiles.json   (raw.json from fetch.mjs)
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. EXPECT 622 refs, 629 verdict files; later refs can only add rows."""
import json, os, re, subprocess as S, sys, tempfile
raw, dst = map(os.path.abspath, sys.argv[1:3])
prs = {p['pr'] for p in json.load(open(raw))['prs']}
url = S.check_output(['git', 'remote', 'get-url', 'origin'], text=True).strip()
spec = []
for l in S.check_output(['git', 'ls-remote', 'origin'], text=True).splitlines():
    ref = l.split('\t')[1]
    m = re.match(r'refs/(?:heads|tags/archive)/(?:probe/(?:pre|rev)-|verdict/|review/)(\d{4})(?:-|$)', ref)
    if m and m[1] in prs: spec.append(f'+{ref}:refs/v/{ref[5:]}')
d = tempfile.mkdtemp(); os.environ['TZ'] = 'UTC'
g = lambda *a, i=None: S.run(['git', '-C', d, *a], input=i, capture_output=True, text=True, errors='replace', check=True).stdout
g('init', '-q', '--bare'); g('config', 'remote.o.url', url); g('config', 'remote.o.promisor', 'true')
g('fetch', '-q', '--depth=1', '--filter=blob:limit=60k', '--no-tags', 'o', '--stdin', i='\n'.join(spec) + '\n')
out = []; nrefs = 0
for l in g('for-each-ref', '--format=%(refname)\t%(objectname)\t%(committerdate:iso-strict-local)').splitlines():
    r, s, at = l.split('\t'); nrefs += 1
    for e in g('ls-tree', '-r', s).splitlines():
        meta, path = e.split('\t'); b = path.split('/')[-1].lower()
        if path.lower() not in ('verdict.md', 'draft.md') and not (b.startswith('verdict') and path.count('/') < 2 and b.endswith('.md')): continue
        blob = meta.split()[2]; t = g('cat-file', '-p', blob).strip()
        m = re.match(r'Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})', t); n = re.search(r'(?:pre|rev)-(\d{4})|(?:verdict|review)/(\d{4})', r)
        out.append(dict(pr=n[1] or n[2], ref=r[7:], date=at, path=path, blob=blob, first=t.split('\n')[0][:160], verdict=m and m[1], sha=m and m[2]))
json.dump(out, open(dst, 'w')); print(f'RESULT refs={nrefs} count\nRESULT verdict_files={len(out)} count')
