"""created_at of every merged PR of the s1 window, by `gh api`, 8 at once. RUN (audit-r13-D13-s1): python3 -I <this> out.json"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
W = json.load(open('dev/audit/rounds/round13/D13/s1/window.json'))
def f(n):
    for _ in range(4):
        r = subprocess.run(['gh', 'api', f'repos/tvofi/heatpump_optimizer/pulls/{n}', '--jq', '.created_at'], capture_output=True, text=True)
        if r.returncode == 0: return n, r.stdout.strip()
    raise SystemExit(f'{n}: {r.stderr}')
with ThreadPoolExecutor(8) as e: d = dict(e.map(f, [p['pr'] for p in W['prs'] + W['carried']]))
json.dump(d, open(sys.argv[1], 'w')); print(len(d), 'pulls')
