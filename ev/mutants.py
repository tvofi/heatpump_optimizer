"""Reviewer's mutants of the new rule, each read with --null (want 0) and --returning (want 14)."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
root = os.path.abspath(sys.argv[1]); P = root + "/tools/audit/classes/n_swallowed_failure.py"; S = open(P).read()
M = {
 "rule removed": ("        if cannot_end(h.body, module[f]", "        if False and cannot_end(h.body, module[f]"),
 "local ignored": ("name in local or ", ""), "seen returns True": ("    fn = defs.get(name)\n", "    fn = defs.get(name)\n    if name in seen: return True\n"),
 "decorator ignored": ("fn.decorator_list or ", ""), "await ignored": (" or awaited != isinstance(fn, ast.AsyncFunctionDef)", ""),
 "generator ignored": ("(ast.Yield, ast.YieldFrom)", "()"), "count ignored": ("bound.count(n.name) == 1", "True"),
 "break/continue ignored": ("(ast.Return, ast.Break, ast.Continue)", "(ast.Return,)"), "return ignored": ("(ast.Return, ast.Break, ast.Continue)", "(ast.Break, ast.Continue)"),
 "leave check removed": ("            return False\n    return False\n\n\ndef bound_names", "            pass\n    return False\n\n\ndef bound_names"),
 "else ignored": (" and cannot_end(s.orelse, defs, local, seen):", ":"), "missing else ok": ("s.orelse and cannot_end", "cannot_end"),
 "fall-off raises": ("    return False\n\n\ndef bound_names", "    return True\n\n\ndef bound_names"),
 "if not read": ("isinstance(s, ast.If) and s.orelse", "False and s.orelse"), "return call not read": ("(ast.Expr, ast.Return)) and s.value", "(ast.Expr,)) and s.value"),
}
def run(kv):
    name, (a, b) = kv
    assert S.count(a) == 1, (name, S.count(a))
    q = tempfile.NamedTemporaryFile("w", dir=os.path.dirname(P), prefix="zz_mut_", suffix=".py", delete=False); q.write(S.replace(a, b)); q.close()
    try:
        r = []
        for flag in ("--null", "--returning"):
            o = subprocess.run([sys.executable, q.name, flag], cwd=root, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub"}, timeout=60)
            m = re.search(r"not_narrow_parse=(\d+)", o.stdout); r.append(m.group(1) if m else "crash")
        return name, r
    finally: os.unlink(q.name)
with ThreadPoolExecutor(3) as ex: R = list(ex.map(run, M.items()))
for n, r in R: print("survived" if r == ["0", "14"] else "killed  ", f"null={r[0]} returning={r[1]}", n)
print("RESULT survivors=%d of %d" % (sum(r == ["0", "14"] for _, r in R), len(R)))
