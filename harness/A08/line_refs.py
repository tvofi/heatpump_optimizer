"""C2: `file.py:N` line references in tests/features.py comments (lines 26776-52604) that name a
function; the referenced line must fall inside that function's body at --root.

Rows: the two comments citing the thermostat's set_temperature path as climate.py:<N>.
Null control: a reference built from the function's actual span always lands.
"""
import argparse, ast, os, re
ap = argparse.ArgumentParser(); ap.add_argument("--root", default=".")
a = ap.parse_args()
os.chdir(os.path.abspath(a.root))
src = open("tests/features.py", encoding="utf-8").read().split("\n")
pkg = "custom_components/heatpump_optimizer/"
def span(path, fn):
    t = ast.parse(open(pkg + path, encoding="utf-8").read())
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == fn:
            return n.lineno, n.end_lineno
refs = []
for i, line in enumerate(src[26775:52604], start=26776):
    if line.lstrip().startswith("#") and "set_temperature" in line:
        for m in re.finditer(r"climate\.py:(\d+)", line):
            refs.append((i, "climate.py", "async_set_temperature", int(m.group(1))))
off = 0
for ln, path, fn, n in refs:
    lo, hi = span(path, fn)
    inside = lo <= n <= hi
    off += not inside
    print(f"{'ok  ' if inside else 'FAIL'} tests/features.py:{ln} cites {path}:{n}; {fn} spans {lo}-{hi}")
lo, hi = span("climate.py", "async_set_temperature")
print(f"RESULT refs={len(refs)}")
print(f"RESULT refs_off_target={off}")
print(f"RESULT null_ref_off_target={0 if lo <= lo + 1 <= hi else 1}")
