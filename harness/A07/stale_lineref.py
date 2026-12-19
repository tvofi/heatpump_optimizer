#!/usr/bin/env python3
"""A07 (D5, C2): file:line citations in tests/features.py comments (lines 1-26775)
whose cited production line carries none of the code the same comment names.

Run from the repo root: python3 <this> --root .
Key: for each `<name>.py:<N>` citation inside a D5 comment/docstring unit, the cited
line of custom_components/heatpump_optimizer/<name>.py is read and checked for any
backticked token (identifier or code fragment, >= 4 chars) of the same unit.
RESULT stale_line_citations=<count of citations whose cited line holds none>.
"""
import argparse, re, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
ap.add_argument("--last-line", type=int, default=26775)
a = ap.parse_args()
root = Path(a.root)
sys.path.insert(0, str(root / "tools/audit"))
import text_ledger as tl  # noqa: E402
import ast  # noqa: E402


def enclosing(path, n):
    """Names of every def/class whose span holds line n."""
    out = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.lineno <= n <= (node.end_lineno or node.lineno):
                out.add(node.name)
    return out

text = (root / "tests/features.py").read_text()
units = [u for u in tl.units_of("tests/features.py", text, "D5") if u[1] <= a.last_line]
pkg = root / "custom_components/heatpump_optimizer"
cites = stale = 0
for uid, line, kind, body in units:
    for m in re.finditer(r"([A-Za-z_]\w*\.py):(\d+)", body):
        f, n = pkg / m.group(1), int(m.group(2))
        if not f.exists():
            continue
        cites += 1
        src = f.read_text().split("\n")
        cited = src[n - 1] if n <= len(src) else ""
        toks = [t.strip().rstrip(":") for t in re.findall(r"`+([^`\n]+?)`+", body)]
        toks = [t for t in toks if len(t) >= 4 and not re.fullmatch(r"\w+\.py:\d+.*", t)]
        frag = [re.sub(r"\s+", " ", t) for t in toks]
        hit = [t for t in frag if t in re.sub(r"\s+", " ", cited)]
        hit += sorted(enclosing(f, n) & set(frag))
        ok = bool(hit)
        if not ok:
            stale += 1
        print(f"  L{line} cites {m.group(0)} -> {cited.strip()[:70]!r} tokens={frag[:4]} {'held' if ok else 'STALE'}")
print(f"RESULT citations={cites}")
print(f"RESULT stale_line_citations={stale}")
