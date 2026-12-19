#!/usr/bin/env python3
"""D14 R12 detector, class N-swallowed-failure.

Property: a production except handler that catches an operational failure
(bare/Exception/BaseException/OSError/HomeAssistantError/timeouts/client
errors, i.e. anything broader than an input-parse error) either re-raises,
records the failure at WARNING or above (directly, through log_latch.log_held,
or through a same-module helper that does), or carries the exception object
into state/return value a caller sees. Otherwise the failure is invisible at
Home Assistant's default log level.

Seam     = every ExceptHandler in custom_components/heatpump_optimizer/**/*.py
           (www/ and translations/ excluded) -- the d1-excepts universe.
guarded  = reraise | warned | log_held | carried (exception name used outside a
           logger call) | surfaced (repair issue / notification).
na       = a narrow handler: every caught type is an input-parse/lookup type
           (ValueError, TypeError, KeyError, IndexError, AttributeError,
           ZeroDivisionError, OverflowError, LookupError, ArithmeticError,
           UnicodeError, JSONDecodeError, StopIteration, ImportError,
           ModuleNotFoundError, CancelledError, InvalidOperation,
           NotImplementedError, numpy LinAlgError), or a package class
           deriving from one (DHWWindowError(ValueError), ...) -- a fallback
           or validation predicate, not a swallowed operation.
instance = a broad/operational handler that is none of guarded. The highest
           record it does make (debug/info/none) is printed.
Count key: the handler's AST (its body's records), not any log output.
Run (from a tree root):
  python3 <abs>/detect.py --repo <tree>        (AST only)
"""
import ast
import os
import sys

args = sys.argv[1:]
REPO = os.path.abspath(args[args.index("--repo") + 1] if "--repo" in args else ".")
BASE = os.path.join(REPO, "custom_components", "heatpump_optimizer")

NARROW = {"ValueError", "TypeError", "KeyError", "IndexError", "AttributeError", "ZeroDivisionError",
          "OverflowError", "LookupError", "ArithmeticError", "UnicodeError", "UnicodeDecodeError",
          "UnicodeEncodeError", "JSONDecodeError", "StopIteration", "StopAsyncIteration", "ImportError",
          "ModuleNotFoundError", "CancelledError", "InvalidOperation", "NotImplementedError",
          "FloatingPointError", "RecursionError", "GeneratorExit", "LinAlgError"}  # numpy LinAlgError subclasses ValueError
WARN = {"warning", "warn", "error", "exception", "critical", "fatal"}
LOW = {"debug": 1, "info": 2}
SURFACE = {"async_create_issue", "create_issue", "async_create", "persistent_notification"}


def names_of(t):
    if t is None:
        return ["<bare>"]
    if isinstance(t, ast.Tuple):
        return [n for e in t.elts for n in names_of(e)]
    s = ast.unparse(t)
    return [s.split(".")[-1]]


def walk_body(stmts):
    stack = list(stmts)
    while stack:
        n = stack.pop()
        yield n
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        stack.extend(ast.iter_child_nodes(n))


def is_logger_call(c):
    return isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and (
        c.func.attr in WARN or c.func.attr in LOW or c.func.attr == "log") and \
        isinstance(c.func.value, (ast.Name, ast.Attribute)) and \
        "log" in ast.unparse(c.func.value).lower()


def call_name(c):
    f = c.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None


def warns_directly(stmts):
    for n in walk_body(stmts):
        if isinstance(n, ast.Call):
            if is_logger_call(n) and n.func.attr in WARN:
                return True
            if is_logger_call(n) and n.func.attr == "log" and n.args and any(
                    w in ast.unparse(n.args[0]) for w in ("WARNING", "ERROR", "CRITICAL")):
                return True
            if call_name(n) == "log_held":
                return True
    return False


def classify(h, helpers):
    body = h.body
    for n in walk_body(body):
        if isinstance(n, ast.Raise):
            return "guarded", "reraise"
    if warns_directly(body):
        return "guarded", "warned"
    for n in walk_body(body):
        if isinstance(n, ast.Call):
            nm = call_name(n)
            if nm in helpers:
                return "guarded", f"warned via {nm}()"
            if nm in SURFACE or (nm and "issue" in nm.lower() and "create" in nm.lower()):
                return "guarded", "surfaced"
    if h.name:
        logger_args = set()
        for n in walk_body(body):
            if isinstance(n, ast.Call) and is_logger_call(n):
                for a in ast.walk(n):
                    logger_args.add(id(a))
        for n in walk_body(body):
            if isinstance(n, ast.Name) and n.id == h.name and id(n) not in logger_args:
                return "guarded", "carried"
    caught = names_of(h.type)
    if all(c in NARROW for c in caught):
        return "na", "narrow " + "/".join(caught)
    lvl = 0
    for n in walk_body(body):
        if isinstance(n, ast.Call) and is_logger_call(n):
            lvl = max(lvl, LOW.get(n.func.attr, 0))
    rec = {0: "no record", 1: "DEBUG only", 2: "INFO only"}[lvl]
    return "instance", f"{'/'.join(caught)}; {rec}"


def package_narrow():
    """Package exception classes deriving (transitively) from a NARROW type are
    validation errors too (DHWWindowError(ValueError), GridFeeError, ...)."""
    bases = {}
    for dp, dn, fn in os.walk(BASE):
        dn[:] = [d for d in dn if d not in ("www", "translations", "__pycache__")]
        for f in fn:
            if f.endswith(".py"):
                for n in ast.walk(ast.parse(open(os.path.join(dp, f), encoding="utf-8").read())):
                    if isinstance(n, ast.ClassDef):
                        bases[n.name] = [ast.unparse(b).split(".")[-1] for b in n.bases]
    changed = True
    while changed:
        changed = False
        for k, bs in bases.items():
            if k not in NARROW and any(b in NARROW for b in bs):
                NARROW.add(k)
                changed = True


def main():
    package_narrow()
    rows = []
    for dp, dn, fn in os.walk(BASE):
        dn[:] = sorted(d for d in dn if d not in ("www", "translations", "__pycache__"))
        for f in sorted(fn):
            if not f.endswith(".py"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, REPO)
            tree = ast.parse(open(p, encoding="utf-8").read())
            # one level of same-module helpers that themselves warn
            helpers = {d.name for d in ast.walk(tree) if isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef))
                       and warns_directly(d.body)}
            stack = [(tree, "<module>")]
            while stack:
                node, fn_name = stack.pop()
                for c in ast.iter_child_nodes(node):
                    nm = c.name if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else fn_name
                    if isinstance(c, ast.ClassDef):
                        nm = c.name
                    elif isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)) and isinstance(node, ast.ClassDef):
                        nm = f"{node.name}.{c.name}"
                    if isinstance(c, ast.ExceptHandler):
                        v, why = classify(c, helpers)
                        rows.append((rel, c.lineno, fn_name, v, why))
                    stack.append((c, nm))
    rows.sort()
    for rel, ln, fn_name, v, why in rows:
        print(f"{v:8} {rel}:{ln}  {fn_name}  ({why})")
    inst = sum(1 for r in rows if r[3] == "instance")
    na = sum(1 for r in rows if r[3] == "na")
    print(f"RESULT guarded={len(rows) - inst - na} narrow_na={na}")
    print(f"RESULT seams={len(rows)} instances={inst}")


if __name__ == "__main__":
    main()
