"""rises.py: every merged pull request of rounds 11-12 whose body argues a rise under '## Architecture score'.
    python3 rises.py REPO SINCE OUT.json     (reads GitHub through `gh api`; one JSON row per line argued)"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
repo, since, out = sys.argv[1:4]
sys.path.insert(0, 'tools/audit')
ARMS = json.loads(subprocess.run([sys.executable, '-c', "import sys;sys.path.insert(0,'tools/audit');from archscore.vector import *;import json;print(json.dumps([*SCORE_METRICS,*GATE_ONLY]))"], capture_output=True, text=True, check=True).stdout)
def page(n):
    r = subprocess.run(['gh', 'api', f'repos/{repo}/pulls?state=closed&sort=updated&direction=desc&per_page=100&page={n}',
        '--jq', '[.[]|{n:.number,m:.merged_at,t:.title,b:.body,s:.merge_commit_sha}]'], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else {'err': r.stderr[:200]}
with ThreadPoolExecutor(6) as ex: pages = list(ex.map(page, range(1, 25)))
errs = [p for p in pages if isinstance(p, dict)]
prs = {p['n']: p for pg in pages if isinstance(pg, list) for p in pg if p['m'] and p['m'] >= since}
rows = []
for p in prs.values():
    inside = False
    for ln in (p['b'] or '').splitlines():
        if ln.startswith('## '): inside = ln.strip() == '## Architecture score'; continue
        if inside:
            for a in ARMS:
                m = re.search(rf'(?<![\w]){a}(?![\w])[^0-9]{{0,30}}(\d+)\s*(?:->|→|to)\s*(\d+)', ln)
                if m: rows.append({'pr': p['n'], 'title': p['t'][:110], 'merged': p['m'], 'arm': a, 'from': int(m[1]), 'to': int(m[2]), 'why': ln.strip()[:420]})
json.dump({'pages': len(pages), 'errors': errs, 'merged': len(prs), 'rows': rows}, open(out, 'w'), indent=1)
print(len(prs), 'merged', len(rows), 'rows', errs[:2])
