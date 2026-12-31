"""merge_set.py -- D13.M1 null check: the numbers in window.json against the API's own list of merged pull requests.
METRIC: size of the symmetric difference between window.json's merges and every pull request into main whose merged_at
lies between v11.0.0's commit time and the baseline's. RUN: python3 -I dev/audit/rounds/round13/D13/s1/merge_set.py
EXPECT only_api=17 (carried by a batch), only_window=1 (#5048, whose merge is the baseline commit) (network, gh). BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894."""
import json, pathlib, subprocess, datetime as dt
W = json.loads((pathlib.Path(__file__).parent / 'window.json').read_text())
t = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
lo = t(subprocess.check_output(['git', 'log', '-1', '--format=%cI', W['from']], text=True).strip()); hi = t(subprocess.check_output(['git', 'log', '-1', '--format=%cI', W['to']], text=True).strip())
api = set(); page = 1
while True:
    rows = json.loads(subprocess.check_output(['gh', 'api', f'repos/tvofi/heatpump_optimizer/pulls?state=closed&base=main&sort=updated&direction=desc&per_page=100&page={page}'], text=True))
    api |= {str(r['number']) for r in rows if r['merged_at'] and lo < t(r['merged_at']) <= hi}
    if not rows or t(rows[-1]['updated_at']) < lo: break
    page += 1
mine = {c['pulls'][0] for c in W['commits'] if c['pulls']}
print(f'RESULT merges_api={len(api)} count\nRESULT only_api={len(api - mine)} count {sorted(api - mine)}\nRESULT only_window={len(mine - api)} count {sorted(mine - api)}')
