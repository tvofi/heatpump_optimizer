#!/usr/bin/env python3
"""D14 detector, class N-partial-payload-parse.

Property: a parser that reads one part of a split external payload must read
every sibling part the producer delivers. The split payloads the integration's
producers deliver are day halves: a key spelled with the token ``today`` has a
sibling spelled with ``tomorrow`` (Tibber ``priceInfo.today/tomorrow``,
Nord Pool / ENTSO-E ``raw_today/raw_tomorrow`` and ``today/tomorrow``).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 <abs>/detect.py --repo .
Seams: every (function, family stem) in custom_components/ whose body READS a
day-half key from a mapping -- ``m.get("k")``, ``m["k"]``, or a loop over a
literal tuple/list of keys whose variable is then used as ``m.get(v)`` /
``m[v]`` (AST). A string in a set/whitelist that is never read is not a seam.
Count's key: instance = a seam that reads one half of a stem and not its
sibling in the same function; guarded = reads both.
Expected at baseline 20d2f3a9e: instances=0.
"""
import argparse, ast, os, re

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--pkg", default="custom_components")
a = ap.parse_args()
repo = os.path.abspath(a.repo)
HALF = re.compile(r"^(?P<pre>.*?)(?P<half>today|tomorrow)(?P<post>.*)$")


def key_reads(f):
    """(lineno, key) for every literal-key read inside function f (own body)."""
    out = []
    loops = {}
    for n in ast.walk(f):
        if isinstance(n, ast.For) and isinstance(n.target, ast.Name) and isinstance(n.iter, (ast.Tuple, ast.List)):
            keys = [e.value for e in n.iter.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            if keys:
                used = False
                for m in ast.walk(n):
                    if isinstance(m, ast.Call) and isinstance(m.func, ast.Attribute) and m.func.attr == "get" \
                            and m.args and isinstance(m.args[0], ast.Name) and m.args[0].id == n.target.id:
                        used = True
                    if isinstance(m, ast.Subscript) and isinstance(m.slice, ast.Name) and m.slice.id == n.target.id:
                        used = True
                if used:
                    out += [(n.lineno, k) for k in keys]
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args \
                and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
            out.append((n.lineno, n.args[0].value))
        if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str) \
                and isinstance(n.ctx, ast.Load):
            out.append((n.lineno, n.slice.value))
    return out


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
            stems = {}
            for line, k in key_reads(f):
                m = HALF.match(k)
                if m:
                    stems.setdefault((m["pre"], m["post"]), {}).setdefault(m["half"], line)
            for (pre, post), halves in stems.items():
                line = min(halves.values())
                kind = "guarded" if set(halves) == {"today", "tomorrow"} else "instance"
                seams.append((f"{rel}:{line}", f.name, f"{pre}today{post}/{pre}tomorrow{post}",
                              "+".join(sorted(halves)), kind))
for s in sorted(set(seams)):
    print("SEAM", *s)
print(f"RESULT seams={len(set(seams))} instances={sum(s[-1] == 'instance' for s in set(seams))}")
