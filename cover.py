"""Which changed lines of the new package number_door_diff.py runs. usage: cover.py <before> <after>"""
import ast
import collections
import re
import runpy
import subprocess
import sys
import os

before, after = sys.argv[1], sys.argv[2]
REPO = os.environ["NUMBER_DOOR_REPO"]
PKG = "custom_components/heatpump_optimizer"


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, check=True).stdout


changed = collections.defaultdict(set)
current = None
for line in git("diff", "-U0", f"{before}..{after}", "--", PKG).split("\n"):
    if line.startswith("+++ "):
        current = line[6:].split("/")[-1] if line.endswith(".py") else None
    elif current and (m := re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)):
        start, n = int(m.group(1)), int(m.group(2) or 1)
        changed[current] |= set(range(start, start + n))

seen = collections.defaultdict(set)


def tracer(frame, event, arg):
    name = frame.f_code.co_filename
    if after[:8] not in name and "new" not in name:
        return None
    if "heatpump_optimizer" not in name:
        return None
    short = name.split("/")[-1].split(":")[-1]
    if short not in changed:
        return None

    def inner(fr, ev, _arg):
        if ev == "line":
            seen[short].add(fr.f_lineno)
        return inner
    seen[short].add(frame.f_lineno)
    return inner


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = ["number_door_diff.py", before, after]
out = open(os.devnull, "w")
keep = sys.stdout
sys.stdout = out
sys.settrace(tracer)
try:
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "number_door_diff.py"), run_name="__main__")
except SystemExit:
    pass
finally:
    sys.settrace(None)
    sys.stdout = keep
total = ran = 0
for name in sorted(changed):
    src = git("show", f"{after}:{PKG}/{name}")
    tree = ast.parse(src)
    lines = src.split("\n")
    stmt = {}
    where = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for inner in ast.walk(node):
                if isinstance(inner, ast.stmt) and inner is not node:
                    where[inner.lineno] = node.name
                    header_end = inner.body[0].lineno - 1 if getattr(inner, "body", None) else inner.end_lineno
                    for k in range(inner.lineno, max(inner.lineno, header_end) + 1):
                        stmt[k] = inner.lineno
    missing = {}
    for k in sorted(changed[name]):
        if k not in stmt or not lines[k - 1].strip() or lines[k - 1].strip().startswith(("#", '"""')):
            continue
        first = stmt[k]
        node_lines = [j for j, f in stmt.items() if f is first or f == first]
        total += 1
        if any(j in seen[name] for j in node_lines):
            ran += 1
        elif "\"\"\"" not in lines[first - 1]:
            missing[first] = where.get(first, "-")
    for first, fn in missing.items():
        print(f"{name}:{first}\t{fn}\t{lines[first - 1].strip()[:150]}")
print(f"RESULT changed_statement_lines={total} ran={ran}", {k: len(v) for k, v in list(seen.items())[:3]})
