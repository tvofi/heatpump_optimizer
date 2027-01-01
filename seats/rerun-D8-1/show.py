"""Rerun the remaining harnesses' main command, keeping each one's whole output, for the leave-one-out step."""
import json, os, subprocess
h = os.path.expanduser('~')
for f in json.load(open(h + '/rerun-D8-1/INPUT.json')):
    if f['id'] not in ('D8-s1-04', 'D8-s1-72', 'D8-s2-01', 'D8-s2-71', 'D8-s2-72', 'D8-s2-73', 'D8-s2-74'):
        continue
    repo = h + ('/work/tree-noad' if f['id'] == 'D8-s2-72' else '/audit-r13-baseline')
    cmd = f['judge_batch']['run'] + (' --table' if f['id'] == 'D8-s2-01' and False else '')
    p = subprocess.run(cmd, shell=True, cwd=repo, capture_output=True, text=True)
    open(h + '/work/out-' + f['id'] + '.txt', 'w').write(p.stdout)
    print('done', f['id'], p.returncode, flush=True)
