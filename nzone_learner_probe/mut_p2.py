"""mut_p2.py BASE [K/N]: every unpinned mutation site on production lines added since BASE, against this group's own checks.

Fast first (the model sections), then the cycle section for what the fast one lets live. One line per site; survivors again at the end.
"""
import concurrent.futures as cf
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd(); BASE = sys.argv[1]; K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '1/1').split('/'))
FAST = r'''
import os, sys
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
s = open('tests/features_model.py').read(); i = s.index('# R12-NZONE-LEARNER part 1:'); h = s[:s.index('\nR = Results(')]
e = s.index('R.section("R12-SEAM-learners-sysid-F'); r = s[s.index('\nR = Results('):].split('\n')[1]
g = {'__name__': 'x', '__file__': os.path.abspath('tests/features_model.py')}
exec(compile(h + '\n' + r + '\n' + s[i:e], 'tests/features_model.py', 'exec'), g)
'''
SLOW = r'''
import os, sys
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
s = open('tests/features_cycle.py').read(); k = s.index('R = Results(')
i = s.index('from homeassistant.exceptions import HomeAssistantError as _FF_HAError'); j = s.index('from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FF_Coord')
a = s.index('R.section("R12-NZONE-LEARNER: zone groups'); b = s.index('sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))')
h = s[:s.index('\n', k)] + '\n' + s[i:s.index('\n', j)] + '\n_FF_WX = "weather.home"\n'
exec(compile(h + s[a:b], 'tests/features_cycle.py', 'exec'), {'__name__': 'x', '__file__': os.path.abspath('tests/features_cycle.py')})
'''
ENV = {**os.environ, 'PYTHONPATH': 'tests/hastub', 'PYTHONDONTWRITEBYTECODE': '1', 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'}


def run(tree, code, limit):
    try:
        r = subprocess.run([sys.executable, '-c', code], cwd=tree, env=ENV, capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return 'timeout'
    bad = re.findall(r'^\s*FAIL (.{0,90})', r.stdout, re.M)
    return f'FAIL {len(bad)}: {bad[0]}' if bad else (f'error: {r.stderr.strip().splitlines()[-1][:120]}' if r.returncode else '')


def added(base):
    out, f = {}, None
    for l in subprocess.run(['git', 'diff', '-U0', base, 'HEAD', '--', 'custom_components'], capture_output=True, text=True).stdout.splitlines():
        if l.startswith('+++ '): f = l[6:]
        elif m := re.match(r'@@ -\S+ \+(\d+)(?:,(\d+))? @@', l): out.setdefault(f, set()).update(range(int(m[1]), int(m[1]) + int(m[2] or 1)))
    return out


sys.path.insert(0, 'tests'); import mutation_table as mt  # noqa: E402
new, L = added(BASE), mt.load_budgets()
sites = [s for s in mt.unpinned_sites(L, mt.inventory()) if s['line'] in new.get(str(s['file']).split(str(ROOT) + '/')[-1], ())][K - 1::N]
print('sites', len(sites), flush=True)
for name, code in (('fast', FAST), ('slow', SLOW)):
    print('null control', name, run(ROOT, code, 1800) or 'green', flush=True)
W = int(os.environ.get('JOBS', os.cpu_count() or 2)); trees = []
for _ in range(W):
    t = Path(tempfile.mkdtemp()); trees.append(t)
    for d in ('custom_components', 'tests', 'tools'): shutil.copytree(ROOT / d, t / d)
    for f in ('VERSION', 'README.md'): (ROOT / f).is_file() and shutil.copy(ROOT / f, t / f)


def drive(s):
    tree = trees.pop(); f = tree / str(s['file']).split(str(ROOT) + '/')[-1]; src = f.read_text()
    try:
        ls = src.split('\n'); k = s['old'].count('\n') + 1; assert ls[s['line'] - 1] == s['old'].split('\n')[0], s
        ls[s['line'] - 1:s['line'] - 1 + k] = [s['new']]; f.write_text('\n'.join(ls))
        got = run(tree, FAST, 600); got = f'fast {got}' if got else (f'slow {g}' if (g := run(tree, SLOW, 1800)) else 'SURVIVES')
    finally:
        f.write_text(src); trees.append(tree)
    print(f"{f.name}:{s['line']} {s['kind']} | {s['old'].strip()[:150]} -> {s['new'].strip()[:150]} => {got}", flush=True)
    return got == 'SURVIVES'


with cf.ThreadPoolExecutor(W) as ex: live = list(ex.map(drive, sites))
print('survivors', sum(live), 'of', len(live))
