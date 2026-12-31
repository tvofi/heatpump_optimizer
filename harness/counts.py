# usage: counts.py <tree>: --seat-counts at the tree against each step's own command run per seat, and what a failing enumerator does
import json, re, subprocess, sys, pathlib, concurrent.futures as cf
root = pathlib.Path(sys.argv[1]); run = lambda *a: subprocess.run([sys.executable, *a], cwd=root, capture_output=True, text=True)
sc = json.loads((root/'dev/audit/config/scopes.json').read_text())
r = run('-I', 'tools/audit/enumerate.py', '--seat-counts', '--git', str(root), '--ref', 'HEAD')
got = {tuple(l.rsplit(' ', 1)[0].split()): int(l.rsplit(' ', 1)[1]) for l in r.stdout.split('\n') if l}
print('rc', r.returncode, 'lines', len(got))
owed = {(f'{d}-{k}', m) for d in ('D5', 'D6', 'D15') for k, bs in sc[d]['seats'].items() for b in bs for m in b['steps']}
print('owned steps with no line:', sorted(owed - set(got)), '| lines for no owned step:', sorted(set(got) - owed))
sys.path[:0] = [str(root/'tools/audit')]
import text_ledger as t
def cells(seat):  # check_scopes' own listing, independent of seat_files
    o = run('tools/audit/check_scopes.py', '--repo', str(root), '--ref', 'HEAD', '--seat', seat); return o.returncode, o.stdout
def outline(f): 
    o = run('tools/audit/text_ledger.py', 'outline', f); return o.returncode, o.stdout, o.stderr
seats = [f'{d}-{k}' for d in ('D5', 'D6') for k in sc[d]['seats']]
with cf.ThreadPoolExecutor(4) as p: raw = dict(zip(seats, p.map(cells, seats)))
tracked = set(subprocess.run(['git', 'ls-files'], cwd=root, capture_output=True, text=True).stdout.split())
for s in seats:
    rc, o = raw[s]; fs = [x for x in t.seat_files(s, str(root), 'HEAD')]; named = {w for w in re.split(r'\s+', o) if w in tracked}
    md = [f for f in fs if f.endswith('.md')]
    print(s, 'rc', rc, 'files', len(fs), 'same as the listing', set(fs) == named, 'md', len(md), 'counts', {m: n for (k, m), n in got.items() if k == s})
