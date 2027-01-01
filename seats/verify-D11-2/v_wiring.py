"""D11-s4-04 and D11-s5-03, own harness. Run from the s5 worktree root: python3 ~/verify-D11-2/v_wiring.py
Metric: tracked .sh/.py/.mjs files directly under tools/audit/seat whose CODE (comments and docstrings out) neither holds a self-test word nor is, by
basename or module name, in any other tool's, workflow's or hook's code, split from those that are started by something; over the whole directory, not one finder's half.
Also: does `selftest_wiring.py --check` change its exit for a planted bare .py, .sh and .mjs (one each)?"""
import ast, os, pathlib, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def code(p):
    s = p.read_text(errors="replace")
    if p.suffix != ".py": return re.sub(r"(?m)(^|\s)(#|//).*$", "", s)
    t = ast.parse(s)
    for n in ast.walk(t):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and ast.get_docstring(n) is not None: n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(t)
F = [f for f in git(ROOT, "ls-files", SEAT).split("\n") if re.fullmatch(SEAT + r"/[^/]+\.(sh|py|mjs)", f)]
A = {f: code(ROOT / f) for f in git(ROOT, "ls-files", "tools", ".github", ".claude/hooks").split("\n") if f.endswith((".sh", ".py", ".mjs", ".yml")) and (ROOT / f).is_file()}
bare = []
for f in F:
    if re.search(r"self[-_]?test", A[f]) or "selftest" in f: continue
    n = pathlib.Path(f); by = [g for g, t in A.items() if g != f and (re.search(rf"(?<![\w.-]){re.escape(n.name)}", t) or re.search(rf"\bimport {n.stem}\b", t))]
    bare.append(n.name); print("BARE", n.name, "named by:", by[:5])
print(f"RESULT executables={len(F)}\nRESULT bare={len(bare)}")
with tempfile.TemporaryDirectory() as t:
    c = clone(t + "/c"); W = [PY, "-I", f"{SEAT}/selftest_wiring.py", "--check"]; print("RESULT check_rc_unplanted=%s" % run(W, c, 60)[0]); k = 0
    for x, b in (("zz_a.py", "import sys\nsys.exit(3)\n"), ("zz_b.sh", "exit 3\n"), ("zz_c.mjs", "process.exit(3)\n")):
        q = c / SEAT / x; q.write_text(b); git(c, "add", "-A"); k += run(W, c, 60)[0] == 0
    print(f"RESULT planted_bare_passed={k} of 3")
    q = c / SEAT / "zz_d_mutants.py"; q.write_text("print(1)\n"); git(c, "add", "-A"); print("RESULT check_rc_control_named_unstarted=%s (live control: must refuse)" % run(W, c, 60)[0])
tail()
