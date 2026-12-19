"""D14 detector, class N-finally-return.

Property: no return / break / continue escapes a `finally` body anywhere in
the repository's code (Python and JavaScript), so an exception in flight from
the try -- cancellation included -- always propagates.

Command:  PYTHONPATH=tests/hastub python3 harnesses/N-finally-return/detect.py --repo .
Count key: the jump node inside a finally body (AST for .py; brace-matched
           block scan for .js/.mjs/.cjs), not the file name.
Seam:     every finally block in custom_components/, tools/, tests/, .claude/,
          .github/, dev/ (each printed `SEAM <file>:<line> guarded|instance`).
Instance: a finally block holding a jump whose target lies outside it (Python:
          Return; Break/Continue whose loop is outside the finally; nested
          def/lambda/class excluded. JS: `return` not inside a nested
          function/arrow, `break`/`continue` not inside a nested loop/switch).
Output:   one line per seam, then `RESULT seams=<N> instances=<M>`.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import re
import sys
import warnings

SCAN = ("custom_components", "tools", "tests", ".claude", ".github", "dev")
SKIP = {".git", "__pycache__", "node_modules", ".venv"}
LOOPS = (ast.For, ast.AsyncFor, ast.While)
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)


def py_escapes(finalbody):
    out = []

    def walk(node, in_loop):
        if isinstance(node, SCOPES):
            return
        if isinstance(node, ast.Return):
            out.append(node)
        elif isinstance(node, (ast.Break, ast.Continue)) and not in_loop:
            out.append(node)
        for child in ast.iter_child_nodes(node):
            inner = in_loop
            if isinstance(node, LOOPS) and child not in node.orelse:
                inner = True
            walk(child, inner)

    for st in finalbody:
        walk(st, False)
    return out


def scan_py(src, rel):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(src, rel)
        except SyntaxError:
            return None
    seams = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Try, getattr(ast, "TryStar", ast.Try))) and node.finalbody:
            esc = py_escapes(node.finalbody)
            line = node.finalbody[0].lineno - 1
            seams.append((f"{rel}:{line}", [j.lineno for j in esc]))
    return seams


_STRIP = re.compile(r"//[^\n]*|/\*.*?\*/|`(?:\\.|[^`\\])*`|'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\"", re.S)


def _blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))


def scan_js(src, rel):
    code = _STRIP.sub(_blank, src)
    seams = []
    for m in re.finditer(r"\bfinally\s*\{", code):
        start = m.end()
        depth, i = 1, start
        while i < len(code) and depth:
            if code[i] == "{":
                depth += 1
            elif code[i] == "}":
                depth -= 1
            i += 1
        body = code[start:i - 1]
        line = code.count("\n", 0, m.start()) + 1
        esc = []
        # a jump nested in a function/arrow/loop/switch inside the body is not an escape
        nested = re.search(r"\bfunction\b|=>|\bfor\s*\(|\bwhile\s*\(|\bswitch\s*\(", body)
        for j in re.finditer(r"\b(return|break|continue)\b", body):
            if nested and nested.start() < j.start():
                continue
            esc.append(line + body.count("\n", 0, j.start()))
        seams.append((f"{rel}:{line}", esc))
    return seams


def files(repo):
    for top in SCAN:
        base = os.path.join(repo, top)
        for dp, dns, fns in os.walk(base):
            dns[:] = sorted(d for d in dns if d not in SKIP)
            for fn in sorted(fns):
                if fn.endswith((".py", ".js", ".mjs", ".cjs")):
                    yield os.path.relpath(os.path.join(dp, fn), repo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    a = ap.parse_args()
    seams = instances = unparsable = 0
    for rel in files(a.repo):
        with open(os.path.join(a.repo, rel), encoding="utf-8", errors="replace") as fh:
            src = fh.read()
        got = scan_py(src, rel) if rel.endswith(".py") else scan_js(src, rel)
        if got is None:
            unparsable += 1
            print(f"UNPARSABLE {rel}")
            continue
        for where, esc in got:
            seams += 1
            if esc:
                instances += 1
                print(f"SEAM {where} instance jumps_at={','.join(map(str, esc))}")
            else:
                print(f"SEAM {where} guarded")
    print(f"RESULT unparsable={unparsable} files")
    print(f"RESULT seams={seams} instances={instances}")


if __name__ == "__main__":
    sys.exit(main())
