"""repairs_mutants.py <scratch tree> : puts each round 1 fault back, one at a time, and runs the test files that should notice. Scratch tree only."""
import subprocess as s, sys, os, re, pathlib, concurrent.futures as cf, shutil, time
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); P = 'custom_components/heatpump_optimizer/'
M = {'none': [], 
 'B1 cycle not held to the store limits': [(P+'thermal_model.py', 'return None if target is None else self._one_store_limit(max(self.dhw_tank_setpoint, target + self.dhw_cycle_headroom_c))', 'return None if target is None else max(self.dhw_tank_setpoint, target + self.dhw_cycle_headroom_c)')],
 'B2 unasked shown as layered': [(P+'config_flow.py', '    if val == COMBI_STORE_UNASKED:\n        return None\n', '    if val == COMBI_STORE_UNASKED:\n        return COMBI_STORE_MODES[0]\n')],
 'N3 compares with the set-point only': [(P+'config_flow.py', 'params.buffer_max_temp < max(params.dhw_setpoint, params.dhw_store.store_temp_for_tap(params.dhw_min_temp))', 'params.buffer_max_temp < params.dhw_setpoint')],
 'extra: lower probe never read': [(P+'coordinator.py', 'dt_util.now(), kept, read_lower=params.combi_read_lower_probe)', 'dt_util.now(), kept, read_lower=False)')],
 'extra: migration keeps separate tanks': [(P+'__init__.py', '        if minor < 4:\n', '        if minor < 0:\n')],
 'extra: notice never raised': [(P+'issues.py', 'bool(one_store and combi_store == COMBI_STORE_UNASKED)', 'False')]}
FILES = sys.argv[3].split(',')
def one(a):
    name, f = a; d = pathlib.Path(out/re.sub(r'\W+', '_', name + '_' + f)); shutil.copytree(src, d, symlinks=True, ignore=shutil.ignore_patterns('.git', 'node_modules', 'audit'), dirs_exist_ok=True)
    for p, x, y in M[name]:
        t = (d/p).read_text(); assert t.count(x) == 1, (name, p, t.count(x)); (d/p).write_text(t.replace(x, y))
    e = {**os.environ, 'PYTHONPATH': 'tests/hastub:tests:custom_components', 'PYTHONDONTWRITEBYTECODE': '1', 'OPENBLAS_NUM_THREADS': '1'}; t0 = time.time()
    r = s.run([sys.executable, f'tests/{f}.py'], cwd=d, env=e, capture_output=True, text=True, errors='replace', timeout=900); L = (r.stdout + r.stderr).splitlines()
    F = [l.strip()[:200] for l in L if re.match(r'\s*FAIL\b', l)]; er = [l[:160] for l in L if re.match(r'\w*(Error|Exception):', l)]; shutil.rmtree(d)
    return name, f, r.returncode, round(time.time() - t0), sum(l.strip().startswith('ok ') for l in L), F, er[-1:]
with cf.ThreadPoolExecutor(2) as x:
    for r in x.map(one, [(m, f) for f in FILES for m in M]):
        print(f'{r[1]:18s} {r[0]:40s} rc={r[2]} {r[3]}s ok={r[4]} FAIL={len(r[5])} {r[6]}'); [print('      ', q) for q in r[5][:6]]; sys.stdout.flush()
