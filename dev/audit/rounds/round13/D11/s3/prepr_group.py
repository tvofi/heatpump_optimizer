#!/usr/bin/env python3
"""prepr_group.py: programs with no self-test that only prepr.sh's self-test reads: does it miss them, every refusal emptied?

METRIC: per program, held = prepr.sh --self-test prints a failing line, or exits nonzero, when the program's refusals are emptied.
  The programs are emptied together; a run with a failing line is ended there and split. One run is 20 to 60 minutes.
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/prepr_group.py --clones DIR ; rows go to results_orphans.jsonl; exact."""
import json, os, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import inventory as inv
c = os.path.join(sys.argv[sys.argv.index('--clones') + 1], sys.argv[sys.argv.index('--worker') + 1] if '--worker' in sys.argv else 'w3'); out = os.path.join(H, 'results_orphans.jsonl')
todo = [['tools/audit/repo_root.mjs', 'tools/audit/repo_root.sh', 'tools/policy/brief_lint.mjs', 'tools/pr/hunks.py', 'tools/pr/lang_subsets.py', 'tools/pr/preflight.sh']]
if '--group' in sys.argv: todo = [sys.argv[sys.argv.index('--group') + 1].split(',')]
have = {json.loads(l)['cell'] for l in open(out)}
if 'base @ step:prepr' not in have: open(out, 'a').write(json.dumps(dict(cell='base @ step:prepr', rc=0, sec=3460, fails=[], tail='', note='results_null.jsonl, tools/pr/prepr.sh')) + '\n')
while todo:
    g = [p for p in todo.pop(0) if f'{p} @ step:prepr' not in have]
    if not g: continue
    subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq', shell=True, cwd=c, capture_output=True)
    for p in g:
        b = inv.read(p)
        for s in sorted(inv.sites(p), reverse=True): b = inv.mutate(b, s).decode()
        open(os.path.join(c, p), 'w').write(b)
    t = time.time(); bad = last = ''
    q = subprocess.Popen(['bash', H + '/sandbox.sh', c, '10800', 'bash', 'tools/pr/prepr.sh', '--self-test'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', stdin=subprocess.DEVNULL, env=dict(os.environ, PATH=os.path.dirname(sys.executable) + ':' + os.environ['PATH']))
    for l in q.stdout:
        last = l.strip() or last
        if l.lstrip().startswith('FAIL'): bad = l.strip()[:250]; q.kill(); break
    q.stdout.close(); rc = 1 if bad else q.wait(); print(round(time.time() - t), rc, g, bad or last[:100], flush=True)
    if rc in (-9, 124, 137, 247): raise SystemExit('the box ended it: no verdict')
    if rc and len(g) > 1: m = len(g) // 2; todo[:0] = [g[:m], g[m:]]; continue
    for p in g: open(out, 'a').write(json.dumps(dict(cell=f'{p} @ step:prepr', rc=rc, sec=round(time.time() - t), fails=[bad] if bad else [], tail=last[:200], group=len(g))) + '\n')
