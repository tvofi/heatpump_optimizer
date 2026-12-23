"""Reviewer's mutants of the new rule, each read with --null (want 0) and --returning (want 30) and --star (want 4)."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
root = os.path.abspath(sys.argv[1]); P = root + "/tools/audit/classes/n_swallowed_failure.py"; S = open(P).read()
M = {
 "rule removed": ("        if cannot_end(h.body, module[f]", "        if False and cannot_end(h.body, module[f]"),
 "seen returns True": ("    fn = defs.get(name)\n", "    fn = defs.get(name)\n    if name in seen: return True\n"),
 "seen ignored in guard, body only": ("name in seen or ", "len(seen) > 5 or "),
 "decorator ignored": ("fn.decorator_list or ", ""), "await ignored": (" or awaited != isinstance(fn, ast.AsyncFunctionDef)", ""),
 "generator ignored": ("(ast.Yield, ast.YieldFrom)", "()"), "generator: nested defaults skipped": ("for n in ast.walk(fn)):", "for n in walk_no_defs(fn.body)):"),
 "break/continue ignored": ("(ast.Return, ast.Break, ast.Continue)", "(ast.Return,)"), "return ignored": ("(ast.Return, ast.Break, ast.Continue)", "(ast.Break, ast.Continue)"),
 "leave check removed": ("            return False\n    return False\n\n\ndef mentions", "            pass\n    return False\n\n\ndef mentions"),
 "else ignored": (" and cannot_end(s.orelse, defs, seen):", ":"), "if-body ignored": ("cannot_end(s.body, defs, seen) and ", ""),
 "fall-off raises": ("    return False\n\n\ndef mentions", "    return True\n\n\ndef mentions"),
 "if not read": ("isinstance(s, ast.If) and", "False and"), "return call not read": ("(ast.Expr, ast.Return)) and s.value", "(ast.Expr,)) and s.value"),
 "count ignored": ("named[n.name] == 1", "True"), "count allows two": ("named[n.name] == 1", "named[n.name] <= 2"),
 "star ignored": ("            and not star and", "            and"), "dunder allowed": (' and "__" not in n.name}', "}"),
 "only a leading dunder refused": ('"__" not in n.name}', 'not n.name.startswith("__")}'),
 "loads counted": ("(ast.Attribute, ast.Name)) and isinstance(n.ctx, ast.Load)", "ast.Attribute) and isinstance(n.ctx, ast.Load)"),
 "attribute reads counted": ("(ast.Attribute, ast.Name)) and isinstance(n.ctx, ast.Load)", "ast.Name) and isinstance(n.ctx, ast.Load)"),
 "attribute stores skipped": ("        if isinstance(n, (ast.Attribute, ast.Name)) and", "        if isinstance(n, ast.Attribute) or isinstance(n, ast.Name) and"),
 "keywords skipped": ("        if isinstance(n, (ast.Attribute, ast.Name)) and", "        if isinstance(n, ast.keyword) or isinstance(n, (ast.Attribute, ast.Name)) and"),
 "strings not counted": ("        if isinstance(n, (ast.Attribute, ast.Name)) and", "        if isinstance(n, ast.Constant) or isinstance(n, (ast.Attribute, ast.Name)) and"),
 "match captures not counted": ("        if isinstance(n, (ast.Attribute, ast.Name)) and", "        if isinstance(n, ast.MatchAs) or isinstance(n, (ast.Attribute, ast.Name)) and"),
 "arguments not counted": ("        if isinstance(n, (ast.Attribute, ast.Name)) and", "        if isinstance(n, ast.arg) or isinstance(n, (ast.Attribute, ast.Name)) and"),
 "imports not counted": ("        if isinstance(n, (ast.Attribute, ast.Name)) and", "        if isinstance(n, ast.alias) or isinstance(n, (ast.Attribute, ast.Name)) and"),
 "bytes not decoded": ('v.decode("latin-1") if isinstance(v, bytes) else v', "v"),
 "whole text only, no words": ('re.findall(r"\\w+", v)', "[v]"),
 "first word only": ('re.findall(r"\\w+", v)', 're.findall(r"\\w+", v)[:1]'),
 "module level only": ("    for n in ast.walk(tree):\n        if isinstance(n, (ast.Attribute", "    for n in walk_no_defs(tree.body):\n        if isinstance(n, (ast.Attribute"),
}
def run(kv):
    name, (a, b) = kv
    assert S.count(a) == 1, (name, S.count(a))
    q = tempfile.NamedTemporaryFile("w", dir=os.path.dirname(P), prefix="zz_mut_", suffix=".py", delete=False); q.write(S.replace(a, b)); q.close()
    try:
        r = []
        for flag in ("--null", "--returning", "--star"):
            o = subprocess.run([sys.executable, q.name, flag], cwd=root, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub"}, timeout=60)
            m = re.search(r"not_narrow_parse=(\d+)", o.stdout); r.append(m.group(1) if m else "crash")
        return name, r
    finally: os.unlink(q.name)
with ThreadPoolExecutor(3) as ex: R = list(ex.map(run, M.items()))
for n, r in R: print("survived" if r == ["0", "30", "4"] else "killed  ", f"null={r[0]} returning={r[1]} star={r[2]}", n)
print("RESULT survivors=%d of %d" % (sum(r == ["0", "30", "4"] for _, r in R), len(R)))
