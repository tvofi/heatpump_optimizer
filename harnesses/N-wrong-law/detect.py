#!/usr/bin/env python3
"""D14 detector, class N-wrong-law.

Property: a function whose docstring states its law as an inline-code formula
(````expr```` that parses as a Python arithmetic expression after reading
``x``/``×``/``·`` as ``*`` and ``−`` as ``-``) must implement that formula:
some subexpression of the body must equal it, operator for operator.

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 <abs>/detect.py --repo .
Seams: every (function, documented formula) in custom_components/ (AST).
Count's key, per seam:
  guarded   - a body subexpression is structurally equal to the formula
              (``float(v)``/``np.float64(v)`` read as ``v``; commutative
              ``+``/``*`` operands sorted);
  instance  - no equal subexpression, but one uses exactly the formula's
              names and constants with a different operator tree (the
              wrong-operator / wrong-sign shape: ``1 + d*k`` for ``1 - d*k``);
  unmatched - the formula's names never co-occur in one body subexpression
              (written in other words than the code; listed, not counted).
Expected at baseline 20d2f3a9e: instances=0.
"""
import argparse, ast, os, re

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--pkg", default="custom_components")
a = ap.parse_args()
repo = os.path.abspath(a.repo)
SPAN = re.compile(r"``([^`]+?)``")


def parse_formula(t):
    if re.search(r"\.(py|json|mjs|md)\b|[A-Za-z]-[A-Za-z]|hpo-|\d{4}-", t):
        return None  # a path, a hyphenated word or a date, not a formula
    s = t.replace("×", "*").replace("·", "*").replace("−", "-").replace("²", "**2")
    s = re.sub(r"(?<=[\w)\]])\s+x\s+(?=[\w(])", " * ", s)
    if "=" in s and "==" not in s:
        s = s.split("=")[-1]
    try:
        e = ast.parse(s.strip(), mode="eval").body
    except SyntaxError:
        return None
    if not any(isinstance(m, ast.BinOp) for m in ast.walk(e)):
        return None
    if not any(isinstance(m, (ast.Name, ast.Attribute)) for m in ast.walk(e)):
        return None
    if any(isinstance(m, (ast.Call, ast.Compare, ast.Lambda, ast.Subscript)) for m in ast.walk(e)):
        return None
    return e


class Norm(ast.NodeTransformer):
    def visit_Call(self, n):
        self.generic_visit(n)
        f = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
        if f in ("float", "float64", "asarray") and len(n.args) == 1:
            return n.args[0]
        return n

    def visit_Attribute(self, n):
        self.generic_visit(n)
        if isinstance(n.value, ast.Name) and n.value.id in ("self", "const", "C", "p", "params"):
            return ast.Name(id=n.attr, ctx=ast.Load())
        return n

    def visit_BinOp(self, n):
        self.generic_visit(n)
        if isinstance(n.op, (ast.Add, ast.Mult)):
            l, r = sorted([n.left, n.right], key=ast.dump)
            n.left, n.right = l, r
        return n

    def visit_Constant(self, n):
        if isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return ast.Constant(value=float(n.value))
        return n


def key(e):
    return ast.dump(Norm().visit(ast.parse(ast.unparse(e), mode="eval").body), annotate_fields=False)


def atoms(e):
    out = []
    for m in ast.walk(e):
        if isinstance(m, ast.Name):
            out.append(m.id)
        elif isinstance(m, ast.Attribute):
            out.append(m.attr)
        elif isinstance(m, ast.Constant) and isinstance(m.value, (int, float)):
            out.append(repr(float(m.value)))
    return sorted(out)


def nrm(e):
    return Norm().visit(ast.parse(ast.unparse(e), mode="eval").body)


seams = []
for root, _, files in os.walk(os.path.join(repo, a.pkg)):
    for fn in sorted(files):
        if not fn.endswith(".py"):
            continue
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, repo)
        tree = ast.parse(open(p, encoding="utf-8").read())
        for f in ast.walk(tree):
            if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            doc = ast.get_docstring(f)
            if not doc:
                continue
            body = f.body[1:] if f.body and isinstance(f.body[0], ast.Expr) else f.body
            subs = [m for s in body for m in ast.walk(s) if isinstance(m, ast.expr)]
            keys = None
            for span in SPAN.findall(doc.replace("\n", " ")):
                e = parse_formula(span)
                if e is None:
                    continue
                if keys is None:
                    keys = {}
                    for m in subs:
                        try:
                            nm = nrm(m)
                        except Exception:
                            continue
                        keys.setdefault(ast.dump(nm, annotate_fields=False), m)
                kd = key(e)
                if kd in keys:
                    kind = "guarded"
                else:
                    want = atoms(nrm(e))
                    same = [m for m in subs if isinstance(m, ast.BinOp) and atoms(nrm(m)) == want]
                    kind = "instance" if same else "unmatched"
                seams.append((f"{rel}:{f.lineno}", f.name, span.strip()[:70].replace(" ", "\u00a0"), kind))
for s in seams:
    print("SEAM", *s)
print(f"RESULT seams={len(seams)} instances={sum(s[-1] == 'instance' for s in seams)} "
      f"guarded={sum(s[-1] == 'guarded' for s in seams)} unmatched={sum(s[-1] == 'unmatched' for s in seams)}")
