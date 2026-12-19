#!/usr/bin/env python3
"""D14 detector, class N-instrument-locator.

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-instrument-locator/detect.py --repo .
Property: an instrument that hand-maintains a line counter while lexing text
loses a line wherever it consumes a newline without counting it -- a branch
that tests a character for "\\n" and leaves (break/return/continue) before
incrementing the counter, or a branch that skips an escaped character ("\\\\")
without counting the newline it may skip -- so every unit after that point is
reported at the wrong line.
Count key: seams = every `if` whose test compares a character with "\\n" or
"\\\\" by ==/in, inside a Python function under tools/, .claude/workflows/ or
tests/ that hand-maintains a line counter (`<name> += <int or .count(...)>`
where <name> is line/lineno/ln/row/lnum or contains "line" and is not a list);
instance = the seam consumes the newline uncounted; guarded = it counts it.
Python only (AST); .mjs instruments are not read. Baseline SHA 20d2f3a9e5.
"""
import argparse, ast, re
from pathlib import Path

ROOTS = ("tools", ".claude/workflows", "tests")
NAME = re.compile(r"(^|_)(line|lineno|ln|row|lnum)(_|$)|line", re.I)


def counter_names(fn):
    lists = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and isinstance(n.value, (ast.List, ast.ListComp, ast.Constant)) and \
                not (isinstance(n.value, ast.Constant) and isinstance(n.value.value, int)):
            lists |= {t.id for t in n.targets if isinstance(t, ast.Name)}
    out = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.AugAssign) and isinstance(n.op, ast.Add) and isinstance(n.target, ast.Name) \
                and NAME.search(n.target.id) and n.target.id not in lists:
            v = n.value
            if (isinstance(v, ast.Constant) and isinstance(v.value, int) and not isinstance(v.value, bool)) or \
                    (isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr == "count"):
                out.add(n.target.id)
    return out


def char_test(test):
    """'nl' or 'esc' when the test compares something with "\\n" / "\\\\" by == or in."""
    for n in ast.walk(test):
        if isinstance(n, ast.Compare) and all(isinstance(o, (ast.Eq, ast.In)) for o in n.ops):
            for c in [n.left] + n.comparators:
                vals = [c.value] if isinstance(c, ast.Constant) else \
                    [e.value for e in c.elts if isinstance(e, ast.Constant)] if isinstance(c, (ast.Tuple, ast.Set, ast.List)) else []
                if "\n" in vals:
                    return "nl"
                if "\\" in vals:
                    return "esc"
    return None


def counts(node, ctr):
    return any(isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name) and n.target.id in ctr for n in ast.walk(node))


def leaves(node):
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.Break, ast.Return, ast.Continue)):
            return True
        if isinstance(n, (ast.For, ast.While, ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) and n is not node:
            continue
        stack.extend(ast.iter_child_nodes(n))
    return False


def judge(ifnode, kind, ctr):
    if kind == "esc":
        nested_nl = any(isinstance(n, ast.If) and char_test(n.test) == "nl" for s in ifnode.body for n in ast.walk(s))
        return "guarded" if counts(ast.Module(body=ifnode.body, type_ignores=[]), ctr) or nested_nl else "instance"
    return "guarded" if first_event(ifnode.body, ctr) == "count" else "instance"


def first_event(stmts, ctr):
    """'count' when every path through stmts increments the counter before it leaves, else 'leave'/None."""
    for s in stmts:
        if isinstance(s, ast.AugAssign) and isinstance(s.target, ast.Name) and s.target.id in ctr:
            return "count"
        if isinstance(s, (ast.Break, ast.Return, ast.Continue)):
            return "leave"
        if isinstance(s, ast.If):
            a, b = first_event(s.body, ctr), first_event(s.orelse, ctr)
            if "leave" in (a, b) and not (a == "count" and b == "count"):
                return "leave"
            if a == "count" and b == "count":
                return "count"
            if a == "count" or b == "count":
                continue  # counted on one path only; keep scanning for the other path
        elif leaves(s):
            return "leave"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    repo = Path(ap.parse_args().repo).resolve()
    seams = inst = 0
    for root in ROOTS:
        base = repo / root
        if not base.is_dir():
            continue
        for p in sorted(q for q in base.rglob("*.py") if q.is_file()):
            try:
                tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
            except SyntaxError:
                continue
            rel = p.relative_to(repo).as_posix()
            for fn in ast.walk(tree):
                if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                ctr = counter_names(fn)
                if not ctr:
                    continue
                for n in ast.walk(fn):
                    if isinstance(n, (ast.If, ast.While)) and (kind := char_test(n.test)):
                        st = judge(n, kind, ctr)
                        seams += 1
                        inst += st == "instance"
                        print(f"{rel}:{n.lineno} {fn.name} {kind} counter={','.join(sorted(ctr))} {st}")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
