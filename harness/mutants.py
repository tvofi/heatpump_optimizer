"""mutants.py BLOCKS.py ATTACK.py: my own mutants of blocks.py. Is its selftest red on each, and does attack.py's table move?"""
import concurrent.futures as cf, os, subprocess, sys, tempfile
src, att = open(sys.argv[1]).read(), os.path.abspath(sys.argv[2])
M = [("NULL: no change", "KEEP_LOADS, KEEP_DUMPS =", "KEEP_LOADS, KEEP_DUMPS ="),
 ("lane exit: a block without its end", 'or int(any(not b["end"] for b in got["blocks"]))', "or 0"),
 ("lane exit: other inputs", 'or int(bool(got["inputs"]))', "or 0"),
 ("lane exit: rc", 'return got["rc"] or', "return 0 or"),
 ("record exit: a block without its end", 'return rec["rc"] or int(bool(short))', 'return rec["rc"]'),
 ("join exit", "return int(bool(faults))", "return 0"),
 ("block end marked at its first statement", "if last[s.block[i]] == i:", "if True:"),
 ("SystemExit counts as the end of its block", "if i in s.tail:\n                self.ended", "if True:\n                self.ended"),
 ("exception paths of the bytecode ignored", "go = [(target, have) for start, end, target in handlers if start <= x.offset < end]", "go = []"),
 ("functions as bound now not followed", "                todo += names_loaded(v.__code__)\n            elif", "                pass\n            elif"),
 ("methods as bound now not followed", "                        todo += names_loaded(m.__code__)", "                        pass"),
 ("aliases of a changed object not booked", "if v is g[x]:", "if y == x:"),
 ("a change by an unnamed statement not booked", "                        self.wrote[j].add(x)", "                        pass"),
 ("a deleted name still counts as bound", 'have - {x.argval} if x.opname == "DELETE_NAME"', 'have if x.opname == "DELETE_NAME"'),
 ("class attributes outside not watched", "if isinstance(v, type) and v.__module__ == name:", "if False:"),
 ("working directory not watched", 's["cwd",], s["path",] = os.getcwd()', 's["cwd",], s["path",] = ""'),
 ("header not in every lane", "self.base = {i for i, b in enumerate(s.block) if b is None} | s.tail", "self.base = set(s.tail)"),
 ("header's lost check lines not joined", "for b in [*names, HEADER]]", "for b in names]")]
def go(m):
    n, a, b = m
    if src.count(a) != 1: return n, f"NOT APPLIED {src.count(a)}", ""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "blocks.py"); open(f, "w").write(src.replace(a, b))
        r = subprocess.run([sys.executable, "-I", f, "selftest"], capture_output=True, text=True, timeout=60)
        q = subprocess.run([sys.executable, att, f], capture_output=True, text=True, timeout=100, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        verdicts = tuple(l[:8].strip() for l in q.stdout.splitlines() if l[:8].strip() in ("SILENT", "green", "refused"))
        return n, "selftest red" if r.returncode else "selftest GREEN", verdicts
with cf.ThreadPoolExecutor(2) as ex: rows = list(ex.map(go, M))
ref = rows[0][2]
for n, s, v in rows: print(f"{s:15} attack table {'same' if v == ref else 'moved' if v else 'gone'}   {n}")
print(len(rows) - 1, "mutants,", sum("GREEN" in s for _, s, _ in rows[1:]), "survive the selftest")
