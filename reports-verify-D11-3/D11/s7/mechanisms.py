#!/usr/bin/env python3
"""D11-s7 enumerator: the refusal mechanisms in .github/** and tools/{pr,ci}/**, one per line.

metric: one line per mechanism a perturbation can empty --
  tool-site  <file>:<line> <kind>   a statement of a tool (outside its self-test) that refuses
  job        <workflow>:<job>       a workflow (or composite action) job
command:  python3 dev/audit/rounds/round13/D11/s7/mechanisms.py [--sites|--jobs]
expected: the counts in REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
machine:  any (pure parse)
"""
import ast, glob, os, re, subprocess, sys
import yaml

TEST_NAME = re.compile(r"self_?test|_test$|^test_|_control|_fixture|_mutant", re.I)
SKIP = {"tools/ci/sweep_selftest.py"}          # a self-test itself
COLLECT = re.compile(r"^(problems?|errors?|errs?|bad|refus\w*|fail\w*|reds?|findings|viol\w*|reasons?|missing)$")


def nonzero(n):
    if isinstance(n, ast.Constant):
        return n.value not in (0, None, False, True) and isinstance(n.value, (int, str))
    return isinstance(n, ast.JoinedStr) or (isinstance(n, ast.BinOp))


def verdict(v):
    """A returned refusal text: `return "why"`, `return f"why"`, `return False[, why]`."""
    if isinstance(v, ast.Tuple) and v.elts:
        v = v.elts[0]
    if isinstance(v, ast.Constant):
        return v.value is False or (isinstance(v.value, str) and " " in v.value)
    return isinstance(v, ast.JoinedStr)


def py_sites(path, src):
    tree, out = ast.parse(src), []

    def walk(node, intest):
        for ch in ast.iter_child_nodes(node):
            t = intest
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                t = intest or bool(TEST_NAME.search(ch.name))
            if not t:
                k = None
                if isinstance(ch, ast.Raise) and ch.exc is not None:
                    k = "raise"
                elif isinstance(ch, ast.Return) and isinstance(ch.value, ast.Constant) \
                        and type(ch.value.value) is int and ch.value.value != 0:
                    k = "return"
                elif isinstance(ch, ast.Return) and verdict(ch.value):
                    k = "verdict"
                elif isinstance(ch, ast.Expr) and isinstance(ch.value, ast.Call):
                    f = ast.unparse(ch.value.func)
                    if f in ("sys.exit", "exit") and ch.value.args and nonzero(ch.value.args[0]):
                        k = "exit"
                    elif f.endswith(".append") and COLLECT.match(f[:-7].split(".")[-1]):
                        k = "collect"
                if k:
                    out.append((ch.lineno, ch.col_offset, ch.end_lineno, ch.end_col_offset, k))
            walk(ch, t)
    walk(tree, False)
    return out


SH = re.compile(r"(?<![\w.$\"'-])(exit|return) ([1-9]\d*)\b")


def sh_test_range(src):
    """The inline self-test: the `if [ "$1" = --self-test ]` block, or all after an `!=` block."""
    L = src.splitlines()
    for i, l in enumerate(L):
        m = re.match(r'if \[ "\$\{1:-\}" (!?=) "--self-test" \]; then', l)
        if m:
            for e in range(i + 1, len(L)):
                if re.match(r"fi\b", L[e]) and subprocess.run(["bash", "-n"], input="\n".join(L[i:e+1]) + "\n",
                                                              text=True, capture_output=True).returncode == 0:
                    return (e + 2, len(L)) if m[1] == "!=" else (i + 1, e + 1)
    return (0, -1)


def sh_sites(path, src):
    out, fn, intest, here = [], None, False, None
    lo, hi = sh_test_range(src)
    for i, l in enumerate(src.splitlines(), 1):
        if lo <= i <= hi:
            here = None
            continue
        if here:
            if l.strip() == here:
                here = None
            continue
        m = re.match(r"^(?:function )?([A-Za-z_]\w*)\s*\(\)\s*[{(]", l)
        if m:
            fn, intest = m[1], bool(TEST_NAME.search(m[1]))
        if re.match(r"^[})]", l):
            intest = False
        code = re.sub(r"(^|\s)#.*$", "", l)
        h = re.search(r"(?<!<)<<-?\s*[\"']?([A-Za-z_]\w*)[\"']?", code)
        if not intest:
            m = re.match(r'^\s*step "[^"]*" (\$\?|"\$\w+")', code)
            if m and path.endswith("prepr.sh"):
                out.append((i, m.start(1), i, m.end(1), "step"))
            for m in re.finditer(r"(?:\|\||&&|;|\)|^)\s*(die)\s+(?=[\"'$])", code):
                out.append((i, m.start(1), i, m.end(1), "die"))
            for m in SH.finditer(code):
                out.append((i, m.start(), i, m.end(), m[1]))
        if h:
            here = h[1]
    return out


def sites():
    for p in sorted(glob.glob("tools/pr/*") + glob.glob("tools/ci/*")):
        if p in SKIP or not p.endswith((".py", ".sh")):
            continue
        src = open(p, encoding="utf-8").read()
        for s in (py_sites if p.endswith(".py") else sh_sites)(p, src):
            yield (p,) + s


def jobs():
    for p in sorted(glob.glob(".github/workflows/*.yml")):
        d = yaml.safe_load(open(p, encoding="utf-8"))
        for j, b in d["jobs"].items():
            yield os.path.basename(p), j, b
    for p in sorted(glob.glob(".github/actions/*/action.yml")):
        yield p[len(".github/"):], "runs", yaml.safe_load(open(p, encoding="utf-8"))["runs"]


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--jobs" not in a:
        for p, l, c, el, ec, k in sites():
            print(f"tool-site\t{p}:{l}:{c}\t{k}")
    if "--sites" not in a:
        for w, j, _ in jobs():
            print(f"job\t{w}:{j}")
