"""Reviewer-built. One mutant per repaired issue, plus a comment-only control per driver, each in its own copy of the
merged head: do the hand-merged test files still kill them? Usage: mut_merged.py <checkout>"""
import os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(sys.argv[1]).resolve(); P = "custom_components/heatpump_optimizer/"
J = [("features_model", "dhw_learning.py", "if heated_interval:", "if heating:", "#4669"),
     ("features_model", "dhw_learning.py", "falling and self.open and", "False and self.open and", "#4669"),
     ("features_inputs", "heat_energy.py", "    if e.unseen:", "    if False:", "#4587"),
     ("features_inputs", "heat_energy.py", "min(UNPLANNED_CHARGE_RISE_K, UNPLANNED_CHARGE_ENERGY_KWH / capacity_kwh_per_c)", "UNPLANNED_CHARGE_RISE_K", "#4647"),
     ("features_inputs", "pump_signals.py", "return parse_bool(old_raw) is False and parse_bool(new_raw) is True", "return False", "#4434"),
     ("features_dhw", "draw_range.py", "return None if ceiling_contradicted(self) else self._ceiling_median()", "return self._ceiling_median()", "#4670"),
     ("features_dhw", "draw_range.py", "keyed = draw.config is not None and draw.config[0] == float(cfg_min_kw)", "keyed = draw.config is not None", "#4670"),
     ("features_dhw", "draw_range.py", None, None, "control"), ("features_model", "dhw_learning.py", None, None, "control"),
     ("features_inputs", "heat_energy.py", None, None, "control")]
def run(j):
    t, f, old, new, tag = j; d = Path(tempfile.mkdtemp()); t0 = time.time()
    try:
        subprocess.run(f"git -C {R} archive HEAD | tar -x -C {d}", shell=True, check=True)
        s = (d/P/f).read_text()
        if old is None: s += "# null\n"
        else:
            assert s.count(old) == 1, (f, old, s.count(old)); s = s.replace(old, new)
        (d/P/f).write_text(s)
        r = subprocess.run([sys.executable, f"tests/{t}.py"], cwd=d, env={**os.environ, "PYTHONPATH": "tests/hastub:custom_components:tests"}, capture_output=True, text=True, timeout=600)
        n = [l.strip()[:100] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
        return f"{tag} {f} | {new} | {t} rc={r.returncode} fails={len(n)} {n[:1]} {'' if n or not r.returncode else r.stderr[-160:]!r} {time.time()-t0:.0f}s"
    except Exception as e: return f"{tag} {f} | {new} | HARNESS {e!r}"
    finally: shutil.rmtree(d)
print("head", subprocess.check_output(["git", "-C", R, "rev-parse", "HEAD"], text=True).strip(), flush=True)
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(run, J): print(l, flush=True)
