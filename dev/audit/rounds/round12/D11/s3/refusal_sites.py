#!/usr/bin/env python3
"""Enumerate the refusal sites of a mechanism and write each one's emptied form.

metric: one site = one statement that refuses (non-zero return/exit, a raise/throw, or an append/push to a
        problem list) outside the tool's own self-test code; its mutant makes that one statement pass.
run:    python3 dev/audit/rounds/round12/D11/s3/refusal_sites.py <file>...   (one line per site)
expect: the site list at the baseline, exact
baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64, 4 cpu
"""
import ast, re, sys
SELF = re.compile(r"self_?-?test|selftest|(^|_)tests?(_|$)|^_?(arm|expect|plant|mutant|case|check_arm)s?(_|$)", re.I)
PROB = re.compile(r"^(_?(problems?|errors?|errs|failures?|fails?|failed|bad|refus\w*|violations?|issues|reds?|missing|out_of\w*|complaints?|defects?|faults?|breaches|offen\w*))$", re.I)
USAGE = re.compile(r"usage|unknown (arg|opt|command|flag)|unrecogni[sz]ed|needs? an? (arg|value)|__doc__|argparse", re.I)

def _name(n):
    return n.id if isinstance(n, ast.Name) else n.attr if isinstance(n, ast.Attribute) else ""

def _nonzero(n):
    if isinstance(n, ast.Constant): return n.value is not None and n.value is not False and n.value != 0 and (type(n.value) in (int, str))
    if isinstance(n, ast.IfExp): return _nonzero(n.body) or _nonzero(n.orelse)
    return False

def py_sites(src):
    tree = ast.parse(src); lines = src.splitlines(keepends=True); out = []
    def edit(node, text):
        # byte offsets -> replace the statement's span
        a, b = node.lineno - 1, node.end_lineno - 1
        la, lb = lines[a].encode(), lines[b].encode()
        new = la[:node.col_offset].decode() + text + lb[node.end_col_offset:].decode()
        return "".join(lines[:a]) + new + "\n" * (b - a) + "".join(lines[b + 1:])
    def visit(node, fn):
        for ch in ast.iter_child_nodes(node):
            f = fn
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if SELF.search(ch.name): continue
                f = (fn + "." if fn else "") + ch.name
            k = t = None
            if isinstance(ch, ast.Return) and ch.value is not None and isinstance(ch.value, (ast.Constant, ast.IfExp)) and _nonzero(ch.value):
                vals = [ch.value] if isinstance(ch.value, ast.Constant) else [ch.value.body, ch.value.orelse]
                if all(isinstance(v, ast.Constant) and type(v.value) is int for v in vals): k, t = "return", "return 0"
            elif isinstance(ch, ast.Raise) and ch.exc is not None:
                e = ch.exc; nm = _name(e.func) if isinstance(e, ast.Call) else _name(e)
                if nm == "SystemExit":
                    a = e.args[0] if isinstance(e, ast.Call) and e.args else None
                    if a is not None and (_nonzero(a) or isinstance(a, ast.JoinedStr) or isinstance(a, ast.BinOp)): k, t = "exit", "raise SystemExit(0)"
                elif nm: k, t = "raise", "pass"
            elif isinstance(ch, ast.Expr) and isinstance(ch.value, ast.Call):
                c = ch.value
                if isinstance(c.func, ast.Attribute) and c.func.attr == "exit" and _name(c.func.value) == "sys" and c.args and (_nonzero(c.args[0]) or isinstance(c.args[0], (ast.JoinedStr, ast.BinOp))): k, t = "exit", "sys.exit(0)"
                elif isinstance(c.func, ast.Attribute) and c.func.attr in ("append", "extend") and PROB.match(_name(c.func.value)): k, t = "problem", "pass"
            if k:
                ctx = "".join(lines[max(0, ch.lineno - 2):ch.end_lineno])
                out.append((ch.lineno, f or "<module>", k, bool(USAGE.search(ctx)), lines[ch.lineno - 1].strip()[:150], edit(ch, t)))
            visit(ch, f)
    visit(tree, ""); return out

def sh_selftest_lines(src):
    """Lines of a `--self-test` block: from `if ... --self-test ... then` to its `fi`, or a `--self-test)` arm to its `;;`, by indent."""
    L = src.splitlines(); out = set(); i = 0
    # and everything from the self-test function's definition to the line that dispatches it (a `}` at column 0 inside a fixture string ends no function)
    for a, l in enumerate(L):
        if re.match(r"(function\s+)?\w*self_?test\w*\s*\(\)", l):
            d = next((k for k in range(a + 1, len(L)) if re.match(r"\S.*(--self-?test|\bself_?test\b)", L[k]) and not L[k].startswith("#")), None)
            if d: out.update(range(a + 1, d + 1))
    while i < len(L):
        m = re.match(r"(\s*)(if|elif)\b.*self-?test", L[i]) or re.match(r"(\s*)\S*self-?test\S*\)()", L[i])
        if m and not re.search(r";\s*fi\s*$|;;\s*$", L[i]):
            end = re.compile(re.escape(m.group(1)) + (r"(fi|else|elif)\b" if m.group(2) else r"\s*;;")); k = i + 1
            while k < len(L) and not end.match(L[k]) and not (not m.group(2) and L[k].rstrip().endswith(";;")): k += 1
            out.update(range(i + 1, k + 2)); i = k
        elif re.match(r"\S.*self-?test.*&&\s*\{\s*(#.*)?$", L[i]):
            k = i + 1
            while k < len(L) and not L[k].startswith("}"): k += 1
            out.update(range(i + 1, k + 2)); i = k
        i += 1
    return out

def own_verdict(lines, i, fn):
    """The statement that turns the self-test's own failure count into its exit: emptying it cannot be seen by a passing run."""
    ctx = "".join(lines[max(0, i - 4):i + 1])
    return fn.split(".")[-1] in ("main", "<module>", "<main>", "run", "") and bool(re.search(r"self_?-?test", ctx, re.I))

def sh_sites(src):
    lines = src.splitlines(keepends=True); out = []; fn = ""; here = None
    for i, l in enumerate(lines):
        if here:
            if l.strip() == here: here = None
            continue
        m = re.match(r"\s*(?:function\s+)?([\w-]+)\s*\(\)\s*[{(]", l)
        if m and not l[0].isspace(): fn = m.group(1)
        one = m and re.search(r"[})]\s*(#.*)?$", l.rstrip())
        h = re.search(r"<<-?\s*[\"']?(\w+)[\"']?", l)
        code = l.split(" #")[0]
        if not l.lstrip().startswith("#") and not SELF.search(fn) and not re.search(r"--self-?test", "".join(lines[max(0, i - 1):i + 1])):
            if re.search(r"printf '#!|FAIL fixture|\btrap '|^\s*(ck|expect|st|check) ", l): continue  # a stub written by a fixture, a fixture's own failure, a signal trap
            for x in re.finditer(r"\b(exit|return) ([1-9]\d*)\b", code):
                ctx = "".join(lines[max(0, i - 1):i + 1])
                out.append((i + 1, fn or "<main>", x.group(1), bool(USAGE.search(ctx)), l.strip()[:150],
                            "".join(lines[:i]) + l[:x.start(2)] + "0" + l[x.end(2):] + "".join(lines[i + 1:])))
        if h and "<<<" not in l: here = h.group(1)
        if l.startswith("}") or one: fn = ""
    return out

def js_sites(src):
    lines = src.splitlines(keepends=True); out = []; fn = ""
    pats = [("exit", re.compile(r"process\.exit\(\s*([1-9]\d*|[^()]*\?\s*[1-9]\s*:\s*0|[^()]*\?\s*0\s*:\s*[1-9])\s*\)"), "process.exit(0)"),
            ("exit", re.compile(r"process\.exitCode\s*=\s*[1-9]\d*"), "process.exitCode = 0"),
            ("return", re.compile(r"\breturn [1-9]\b(?=\s*[;}])"), "return 0"),
            ("raise", re.compile(r"\bthrow new\b"), "void new"),
            ("problem", re.compile(r"\b(problems?|errors?|errs|failures?|fails?|failed|bad|refusals?|violations?|issues|missing|out|findings)\.push\("), "[].push(")]
    for i, l in enumerate(lines):
        m = re.match(r"(?:export\s+)?(?:async\s+)?function\s+(\w+)|(?:export\s+)?const\s+(\w+)\s*=\s*(?:async\s*)?(?:\(|\w+\s*=>)", l)
        if m: fn = m.group(1) or m.group(2)
        if l.lstrip().startswith(("//", "*", "/*")) or SELF.search(fn): continue
        for k, p, t in pats:
            for x in p.finditer(l):
                out.append((i + 1, fn or "<main>", k, bool(USAGE.search("".join(lines[max(0, i - 1):i + 1]))), l.strip()[:150],
                            "".join(lines[:i]) + l[:x.start()] + t + l[x.end():] + "".join(lines[i + 1:])))
        if re.match(r"\}\)?;?\s*$", l): fn = ""
    return out

def fn_sites(src):
    """Python only: every function outside the self-test code, its body emptied to `return None` (rows whose refusals are computed values)."""
    tree = ast.parse(src); lines = src.splitlines(keepends=True); out = []
    def visit(node, q):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, ast.ClassDef):
                if not SELF.search(ch.name): visit(ch, q + ch.name + ".")
            elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)) and not SELF.search(ch.name):
                b = ch.body[0]
                if b.lineno == ch.lineno: continue
                pad = lines[b.lineno - 1][:len(lines[b.lineno - 1]) - len(lines[b.lineno - 1].lstrip())]
                out.append((ch.lineno, q + ch.name, "emptied", False, lines[ch.lineno - 1].strip()[:150],
                            "".join(lines[:b.lineno - 1]) + pad + "return None\n" + "\n" * (ch.end_lineno - b.lineno) + "".join(lines[ch.end_lineno:])))
    visit(tree, ""); return out

def sites(path):
    src = open(path, encoding="utf-8").read(); lines = src.splitlines(keepends=True)
    st = sh_selftest_lines(src) if path.endswith(".sh") else set()
    return [x for x in all_sites(path, src) if x[0] not in st and not own_verdict(lines, x[0] - 1, x[1])]

def all_sites(path, src):
    return (py_sites if path.endswith(".py") else sh_sites if path.endswith(".sh") else js_sites)(src)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        for ln, fn, k, usage, text, _ in sites(p):
            print(f"{p}:{ln}\t{fn}\t{k}\t{'usage' if usage else 'refusal'}\t{text}")
