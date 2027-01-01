#!/usr/bin/env python3
"""arch_job.py: does tests/arch_score.py miss the arch-score job when it is emptied?

METRIC: 1 when the script's first failing line or traceback, up to its head-edit check of arch-score.yml, appears with the job emptied
  and not with the file unedited. RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/arch_job.py --clones DIR ; exact."""
import os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import jobs as J
c = os.path.join(sys.argv[sys.argv.index('--clones') + 1], 'w1'); res = {}
for arm in ('base', 'empty', 'never'):
    subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq', shell=True, cwd=c, capture_output=True)
    f = c + '/.github/workflows/arch-score.yml'; s = open(f).read()
    if arm != 'base': open(f, 'w').write(J.edit(s, ['arch-score'], arm))
    p = subprocess.Popen(['bash', H + '/sandbox.sh', c, '600', 'env', 'PYTHONPATH=tests/hastub', 'python3', '-u', 'tests/arch_score.py'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', env=dict(os.environ, PATH=os.path.dirname(sys.executable) + ':' + os.environ['PATH']), stdin=subprocess.DEVNULL)
    bad = end = ''; n = 0
    for l in p.stdout:
        n += 1
        if re.match(r'\s*FAIL|\w*Error\b', l): bad = l.strip()[:200]; break
        if 'arch-score.yml: a head edit to tests/structure.py' in l: end = l.strip()[:120]; break
    p.kill(); p.stdout.close(); p.wait(); res[arm] = bad; print(arm, '| lines', n, '| first failing:', bad or '-', '| reached:', end or '-')
for a in ('empty', 'never'): print(f'RESULT arch_score_detects[{a}]={int(bool(res[a]) and not res["base"])} count')
