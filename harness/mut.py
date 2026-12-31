"""usage: mut.py <tree>: each planted revert in closeout.py, its self-test in a copy; prints the FAIL lines."""
import subprocess, sys, pathlib, shutil, tempfile
from concurrent.futures import ThreadPoolExecutor
root = pathlib.Path(sys.argv[1]); src = (root/'tools/audit/seat/closeout.py').read_text()
J = '''            why = "; ".join(filter(None, [row_open(cov.get(m)), *(
                f"unfinished: {str(u.get('what', ''))[:80]}" for u in unfinished if u.get("step") == m)]))
'''
M = {'null, unchanged': (J, J),
 'unfinished dropped': (J, '            why = row_open(cov.get(m))\n'),
 'row dropped': (J, J.replace('row_open(cov.get(m)), ', '')),
 'only the first reason shown': (J, '''            why = row_open(cov.get(m)) or next((f"unfinished: {u.get('what')}" for u in unfinished if u.get("step") == m), "")\n'''),
 'the exception put back for D15': (J, J + '            if d == "D15" and "no bundle was handed" in why:\n                continue\n'),
 'run() no longer refuses': ('    still = round_open(c)\n', '    still = []\n'),
 'owner-only not skipped': ('if scopes.get(d, {}).get("owner_only") is True:', 'if False:')}
def go(kv):
    k, (a, b) = kv; assert src.count(a) == 1, k
    t = pathlib.Path(tempfile.mkdtemp()); w = t/'w'
    shutil.copytree(root, w, ignore=shutil.ignore_patterns('.git', 'node_modules')); (w/'tools/audit/seat/closeout.py').write_text(src.replace(a, b))
    r = subprocess.run([sys.executable, 'tools/audit/seat/closeout.py', '--self-test'], cwd=w, capture_output=True, text=True)
    shutil.rmtree(t); L = (r.stdout + r.stderr).splitlines()
    return k, r.returncode, [l.strip()[:150] for l in L if 'FAIL' in l] or L[-1:]
with ThreadPoolExecutor(4) as p:
    for k, rc, f in p.map(go, M.items()): print(f'{k}: rc {rc}, {len(f)}'); [print('    ', x) for x in f]
