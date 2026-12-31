"""prod_change.py BLOCKS.py: the script is NOT edited; only the code under test changes after the recording. Whole run against lanes and join.
SILENT = the plain whole run is red while every lane exits 0 and join accepts. Lanes run as the program says for such a head (--no-inputs), and once with."""
import collections, os, re, subprocess, sys, tempfile
from pathlib import Path
BLOCKS = os.path.abspath(sys.argv[1])
SCRIPT = '''import json, os, sys
import prod
class _R:
    bad = 0
    def section(self, t): print("--", t)
    def check(self, name, ok): self.bad += not ok; print("  ok  " if ok else "  FAIL", name)
R = _R()
R.section("fills")
R.check("fill answers", prod.fill("x") == 1)
R.section("limit")
R.check("limit is 3", prod.limit() == 3)
R.section("size")
R.check("table starts empty", prod.size() == 0)
R.section("environment")
R.check("no flag", "HPO_X" not in os.environ)
sys.exit(1 if R.bad else 0)
'''
OLD = "import os\nTABLE, LIMIT = {}, 3\ndef fill(k): return 1\ndef limit(): return LIMIT\ndef size(): return len(TABLE)\n"
HEADS = {
    "NULL production unchanged": OLD,
    "NULL a change with no side effect": OLD.replace("def fill(k): return 1", "def fill(k): return 2 - 1"),
    "NULL a plain fault": OLD.replace("def limit(): return LIMIT", "def limit(): return 4"),
    "fill() now leaves a module constant changed": OLD.replace("def fill(k): return 1", "def fill(k):\n    global LIMIT\n    LIMIT = 4\n    return 1"),
    "fill() now keeps an entry in a module table": OLD.replace("def fill(k): return 1", "def fill(k):\n    TABLE[k] = 1\n    return 1"),
    "fill() now sets an environment variable": OLD.replace("def fill(k): return 1", "def fill(k):\n    os.environ['HPO_X'] = '1'\n    return 1"),
}
silent = 0
for name, new in HEADS.items():
    for flags in ([], ["--no-inputs"]):
        with tempfile.TemporaryDirectory() as d:
            env = {**os.environ, "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": ""}
            run = lambda *a: subprocess.run([sys.executable, *a], cwd=d, env=env, capture_output=True, text=True, timeout=60)
            Path(d, "flat.py").write_text(SCRIPT); Path(d, "prod.py").write_text(OLD)
            r = run(BLOCKS, "record", "flat.py", "--rec", "r.json"); assert r.returncode == 0, r.stdout + r.stderr
            Path(d, "prod.py").write_text(new)
            whole = run("flat.py")
            lanes = [run(BLOCKS, "lane", "flat.py", "--rec", "r.json", "--lane", f"{k}/4", "--receipt", f"{k}.rcpt", *flags) for k in range(1, 5)]
            join = run(BLOCKS, "join", "flat.py", "--rec", "r.json", "--receipts", *(f"{k}.rcpt" for k in range(1, 5)))
            green = not join.returncode and not any(x.returncode for x in lanes); bad = bool(whole.returncode) and green; silent += bad
            print(f"{'SILENT' if bad else 'green' if green else 'red':7}{name}{' ' + flags[0] if flags else ''}: whole rc {whole.returncode}, lanes {[x.returncode for x in lanes]}, join {join.returncode}; "
                  f"whole says {re.findall(r'FAIL (.*)', whole.stdout)}")
print("SILENT:", silent, "of", 2 * len(HEADS))
