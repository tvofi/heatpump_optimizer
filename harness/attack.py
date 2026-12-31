"""attack.py BLOCKS.py: small scripts run whole and as lanes through the program's own command line.

Each case: a recorded script (OLD), the head's script (NEW, the same unless said), what to do between. The truth is the plain `python3 script`
run of NEW. SILENT = the whole run is red, or prints other checks, or a check had other inputs, while every lane exits 0 and `join` accepts.
"""
import collections, concurrent.futures as cf, json, os, re, subprocess, sys, tempfile
from pathlib import Path
BLOCKS = os.path.abspath(sys.argv[1])
HEAD = '''import json, os, sys, logging
import prod
KEEP = json.dumps
class _R:
    bad = 0
    def section(self, t): print("--", t)
    def check(self, name, ok): self.bad += not ok; print("  ok  " if ok else "  FAIL", name)
R = _R()
box = {"a": 1}
def grow(b): b["g"] = 1
%s
sys.exit(1 if R.bad else 0)
'''
PROD = "TABLE = {}\nMODE = 'on'\ndef fill(k): TABLE[k] = 1\ndef size(): return len(TABLE)\ndef mode(): return MODE\n"
flat = lambda bl: HEAD % "\n".join(f'R.section("b{n}")\n{b}' for n, b in enumerate(bl, 1))
T = 'R.check("t%d", True)'
C = {}   # name -> (group, old blocks, new blocks or None, lane flags, expect silent for a sound tool: always False)
def case(name, old, new=None, flags=(), hook=None): C[name] = (old, new or old, list(flags), hook)
base = [T % 1, 'R.check("dumps plain", json.dumps(1) == "1")', 'R.check("mode on", prod.mode() == "on")', 'R.check("e", "HPO_X" not in os.environ)']
# controls
case("NULL unchanged script", base)
case("NULL edited block with its own failing check", base, [base[0], base[1].replace('== "1"', '== "2"'), *base[2:]])
case("NULL edited block that prints one more check", base, [base[0] + '\nR.check("new", True)', *base[1:]])
# a new top-level statement with a side effect, whole run red
case("NEW patch of a stdlib attribute never undone", base, [base[0] + '\njson.dumps = lambda x: "p"', *base[1:]])
case("NEW patch of a repository attribute never undone", base, [base[0] + '\nprod.MODE = "off"', *base[1:]])
case("NEW environment variable never taken back", base, [base[0] + '\nos.environ["HPO_X"] = "1"', *base[1:]])
case("NEW whole block with such a patch", base, [base[0], 'prod.MODE = "off"\nR.check("n", True)', *base[1:]])
# a check that is lost
loop = ["grow(box)\n" + T % 1, 'for k in sorted(box): R.check("key " + k, True)']
case("NULL unchanged: checks made in a loop over what an earlier block grew", loop)
tab = ["prod.fill('x')\n" + T % 1, 'for k in sorted(prod.TABLE): R.check("row " + k, True)', T % 3]
case("LOST unchanged: loop over a table the module holds", tab)
case("LOST the same, one word edited in another block", tab, [tab[0], tab[1], 'R.check("t3b", True)'])
cond = ["prod.fill('x')\n" + T % 1, 'if prod.size(): R.check("size", prod.size() == 1)', T % 3]
case("LOST a check under a condition, another block edited", cond, [cond[0], cond[1], 'R.check("t3b", True)'])
bad = ["prod.fill('x')\n" + T % 1, 'if prod.size(): R.check("size", prod.size() == 7)', T % 3]
case("LOST a check that FAILS in the whole run, another block edited", [bad[0], bad[1].replace("7", "1"), bad[2]], bad)
# another input, unchanged script
case("INPUT a module's table differs, the check passes for another reason", ["prod.fill('x')\n" + T % 1, 'R.check("small", prod.size() < 5)'])
# ends early
case("EARLY os._exit(0) in a block", base, [base[0], base[1] + "\nos._exit(0)", *base[2:]])
case("EARLY sys.exit(0) in a block", base, [base[0], base[1] + "\nsys.exit(0)", *base[2:]])
case("EARLY os._exit(0), receipts of an earlier run still there", base, [base[0], base[1] + "\nos._exit(0)", *base[2:]], hook="stale")
case("NOINPUTS a lost script-level link, --no-inputs, join told nothing", ["n = grow(box)\n" + T % 1, 'R.check("k", len(box) >= 1)'], flags=["--no-inputs"], hook="cut")
case("NULL the same with inputs compared", ["n = grow(box)\n" + T % 1, 'R.check("k", len(box) >= 1)'], hook="cut")
case("OTHERTREE a lane's receipt from another version of the code under test", base, hook="tree")

def checks(text): return collections.Counter(re.sub(r"\s+", " ", l.strip()) for l in text.splitlines() if re.match(r"\s+(ok|FAIL|SKIP)\s", l))
def go(item):
    name, (old, new, flags, hook) = item
    env = {**os.environ, "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}
    with tempfile.TemporaryDirectory() as d:
        run = lambda *a: subprocess.run([sys.executable, *a], cwd=d, env=env, capture_output=True, text=True, timeout=60)
        f = Path(d, "flat.py"); f.write_text(flat(old)); Path(d, "prod.py").write_text(PROD)
        r = run(BLOCKS, "record", "flat.py", "--rec", "r.json"); assert r.returncode == 0, r.stdout + r.stderr
        rec = json.loads(Path(d, "r.json").read_text()); rec["seconds"] = [1.0] * len(rec["seconds"])
        if hook == "cut": rec["wrote"] = {i: [x for x in w if x != "box"] for i, w in rec["wrote"].items()}
        Path(d, "r.json").write_text(json.dumps(rec))
        n = len(new)
        lanes = lambda ks=None: [run(BLOCKS, "lane", "flat.py", "--rec", "r.json", "--lane", f"{k}/{n}", "--receipt", f"{k}.rcpt", *flags) for k in ks or range(1, n + 1)]
        f.write_text(flat(new))
        if hook == "stale":   # the same head text, its _exit reached only the second time
            f.write_text(flat(new).replace("os._exit(0)", 'os.path.exists("again") and os._exit(0)')); lanes(); Path(d, "again").write_text("")
        whole = run("flat.py"); got = lanes()
        if hook == "tree": Path(d, "prod.py").write_text(PROD.replace("'on'", "'off'")); whole = run("flat.py"); got = got[:-3] + lanes([k for k in range(n - 2, n + 1) if "mode on" not in got[k - 1].stdout])
        j = run(BLOCKS, "join", "flat.py", "--rec", "r.json", "--receipts", *(str(p) for p in sorted(Path(d).glob("*.rcpt"))))
        union = collections.Counter()
        for g in got: union |= checks(g.stdout)
        a = checks(whole.stdout); lost = sorted((a - union).elements())
        green = all(g.returncode == 0 for g in got) and j.returncode == 0
        verdict = "SILENT" if green and (whole.returncode or lost) else "green" if green else "refused"
        if name.startswith("INPUT") and green or name.startswith("NOINPUTS") and green: verdict = "SILENT"
        return name, verdict, whole.returncode, [g.returncode for g in got], j.returncode, lost, (j.stdout.strip().splitlines() or [""])[0][:110]
with cf.ThreadPoolExecutor(3) as ex: rows = list(ex.map(go, C.items()))
for name, v, w, g, j, lost, say in rows: print(f"{v:8}{name}\n        whole rc {w}, lanes {g}, join {j}, lost {lost}; {say}")
print("SILENT:", sum(r[1] == "SILENT" for r in rows), "of", len(rows))
