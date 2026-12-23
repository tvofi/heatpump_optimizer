"""Reviewer's mutants: each in its own copy, run in parallel. mut.py <src worktree> <outdir>"""
import pathlib, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
P = "custom_components/heatpump_optimizer/"
RT = "self.step_pending = tail is not None and await tail(**kwargs)"
M = {  # name: (file, old, new, script)
 "inert": (P+"arbiter_record.py", "keep its own answer, whether", "keep its own reply, whether", "tests/features_actuation.py"),
 "run_tail_drop_answer": (P+"arbiter_record.py", RT, "tail is not None and await tail(**kwargs)", "tests/features_actuation.py"),
 "run_tail_never_runs": (P+"arbiter_record.py", RT, "self.step_pending = False", "tests/features_actuation.py"),
 "cycle_skips_tail": (P+"coordinator.py", "await held.run_tail(self._async_step_tail)", "pass", "tests/features_actuation.py"),
 "valve_no_delivers_to": (P+"coordinator.py", "if not delivers_to(self.hass.states.get(entity_id)) or not await valve.command(", "if not await valve.command(", "tests/features_actuation.py"),
 "write_no_latch": (P+"pump_arbiter.py", '        log_held(coord.entry, key, True, "Pump duty: writing', '        _LOGGER.warning("Pump duty: writing', "tests/features_actuation.py"),
 "supply_no_latch": (P+"pump_arbiter.py", '        log_held(entry, key, True, "Error toggling', '        _LOGGER.warning("Error toggling', "tests/features_actuation.py"),
 "step_cut_unstamped": (P+"pump_arbiter.py", "    held.step_cut = step\n", "", "tests/features_actuation.py"),
 "hold_modules": ("tools/audit/product_reads.py", ', "disinfection", "pump_mode")', ")", "tools/audit/product_reads.py --self-test"),
}
def run(n):
    f, old, new, cmd = M[n]; d = out/("t_"+n)
    shutil.copytree(src, d, symlinks=True, ignore=shutil.ignore_patterns("__pycache__", "node_modules"))
    p = d/f; s = p.read_text(); assert s.count(old) == 1, (n, s.count(old)); p.write_text(s.replace(old, new))
    r = subprocess.run([sys.executable, *cmd.split()], cwd=d, capture_output=True, text=True, env={**__import__("os").environ, "PYTHONPATH": "tests/hastub"})
    t = r.stdout + r.stderr; (out/f"{n}.log").write_text(t); shutil.rmtree(d)
    bad = [l[:170] for l in t.splitlines() if re.match(r"\s*(FAIL|not ok|Traceback)", l)]
    return f"{n}: rc={r.returncode} fails={len(bad)}\n" + "".join(f"    {b}\n" for b in bad[:4])
with ThreadPoolExecutor(2) as ex:
    for l in ex.map(run, M): print(l, end="", flush=True)
