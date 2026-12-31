"""run.py LANE.PY MUTATION_TABLE.PY: today's kill rule and the design's (stop at the first new FAIL) on planted mutants of prod.py."""
import subprocess, sys, importlib.util, os
lane, mt = sys.argv[1:3]
sys.path.insert(0, os.path.dirname(mt)); sp = importlib.util.spec_from_file_location("mt", mt); m = importlib.util.module_from_spec(sp); sys.modules["mt"] = m; sp.loader.exec_module(m)
src = open("prod.py").read()
sh = lambda *a: subprocess.run([sys.executable, *a], capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
def SR(p):
    import inspect; f = {"rc": p.returncode, "stdout": p.stdout, "stderr": p.stderr}; g = [k for k in m.ScriptRun.__dataclass_fields__] if hasattr(m.ScriptRun, "__dataclass_fields__") else list(m.ScriptRun._fields)
    return m.ScriptRun(**{k: f[k] for k in g if k in f}, **{"failed": (), "seconds": 0.0})
c = sh("t2.py"); open("known2.txt", "w").write(c.stdout); base = SR(c); print("clean rc", c.returncode, "| planted FAIL lines", c.stdout.count("  FAIL "))
for n, a, b in (("null: unchanged", "", ""), ("equivalent for every check, moves a number in a planted line", "LIMIT = 5", "LIMIT = 6"), ("real fault, its FAIL line has a planted line's name", "min(x, LIMIT)", "min(x, LIMIT) if x > 0 else 1"), ("real fault with its own name", "min(x, LIMIT)", "min(x, 1)"), ("never read", "NOTE = 7", "NOTE = 8"), ("driver only refuses (exit 2, no check red)", "NOTE = 7", "NOTE = 99"), ("crash before any check", "LIMIT = 5", "LIMIT = None"),):
    open("prod.py", "w").write(src.replace(a, b) if a else src); r = sh("t2.py"); s = sh(lane, "whole", "t2.py", "--stop", "--known", "known2.txt"); open("prod.py", "w").write(src)
    print(f"  {n:<62} today: {'killed' if m.killed('t2.py', SR(r), base) else 'lives '}  stop: {'killed' if s.returncode else 'lives '}  | {s.stdout.strip().splitlines()[-1][:70]}")
