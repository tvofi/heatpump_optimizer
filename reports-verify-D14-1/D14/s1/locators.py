"""D14-s1: N-instrument-locator over every class detector, not only text_ledger. A reported path:line must exist and be code.
Metric: bad_locations = distinct path:line pairs a tools/audit/classes script prints that name a missing file, a line past
  the file's end, or a blank line. Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/locators.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: see REPORT.md (exact); --perturb: up.
Hooked: tools/audit/classes/*.py stdout. Perturbation: each reported line shifted by 100000. Machine: box B7. Counts only.
"""
import hdr, sys, os, re, glob, subprocess, concurrent.futures as cf
PK = "custom_components/heatpump_optimizer/"; P = "--perturb" in sys.argv
S = [f for f in sorted(glob.glob("tools/audit/classes/*.py")) if os.path.basename(f) not in ("ratchet.py","pkg_types.py","__init__.py")]
def run(f):
    p = subprocess.run([sys.executable, f] + (["--no-card"] if "step_grid" in f else []), capture_output=True, text=True); return f, p.returncode, p.stdout
bad = tot = 0
with cf.ThreadPoolExecutor(3) as ex:
    for f, rc, out in ex.map(run, S):
        locs = {(a, int(b)) for a, b in re.findall(r"([\w./-]+\.(?:py|js|mjs|sh|json|md)):(\d+)", out)}; b = []
        for path, ln in locs:
            c = [x for x in (path, PK+path, PK+"www/"+path) if os.path.isfile(x)]
            if P: ln += 100000
            L = open(c[0], encoding="utf-8").read().splitlines() if c else []
            if not c or ln < 1 or ln > len(L) or not L[ln-1].strip(): b.append((path, ln))
        tot += len(locs); bad += len(b); print(f"SEAM {os.path.basename(f)} rc={rc} locations={len(locs)} bad={len(b)} {b[:4]}", flush=True)
print(f"RESULT scripts={len(S)} scripts"); print(f"RESULT locations={tot} lines"); print(f"RESULT bad_locations={bad} lines"); hdr.tail()
