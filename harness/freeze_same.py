"""features_freeze.refusals of the base and of the head on the same planted texts, twice in one process, and the kept tree unchanged by use.
usage: freeze_same.py <work tree>; prints one line per case, to be compared between the two sides."""
import ast, hashlib, importlib.util, json, os, sys
from pathlib import Path
W = Path(sys.argv[1]).resolve(); os.chdir(W); sys.path[:0] = [str(W/"tests"), str(W/"dev/audit/harnesses")]
import features_freeze as f
F = Path(f.FROZEN_SCRIPT).read_text(); M = json.loads(Path(f.MANIFEST).read_text()); P = Path(f.PLANTS).read_text()
import re
fn = next(n for n in ast.parse(F).body if isinstance(n, ast.FunctionDef)); src = ast.get_source_segment(F, fn)
pf = next(n for n in ast.parse(P).body if isinstance(n, ast.FunctionDef)); psrc = ast.get_source_segment(P, pf)
real = {str(p): p.read_text() for p in sorted(Path("tests").glob("features_*.py")) if p.stem[9:] in f.ALL_SEAMS}
one = "tests/features_dhw.py"; base = real[one]
cases = {"clean": (F, real), "grown": (F + "# a\n", real), "copy of a frozen def": (F, {one: base + "\n\n" + src + "\n"}), "copy of a plants def": (F, {one: base + "\n\n" + psrc + "\n"}),
 "renamed copy": (F, {one: base + "\n\n" + src.replace("def " + fn.name, "def other_name", 1) + "\n"}), "names features": (F, {one: "import features\n" + base}),
 "wrong seam name": (F, {"tests/features_nosuch.py": base}), "frozen def edited, old copy": (F.replace(src, src + "\n    planted = 1", 1), {one: base + "\n\n" + src + "\n"}), "clean again": (F, real)}
import inspect
kw = {"plants_source": P} if "plants_source" in inspect.signature(f.refusals).parameters else {}
for n, (t, s) in cases.items():
    r = f.refusals(t, M, s, **kw); print(f"{n:30} {len(r)} {hashlib.sha256(json.dumps(r).encode()).hexdigest()[:12]} {(r or [''])[0][:70]}")
if hasattr(f, "frozen_parse"): print("kept tree unchanged by use:", ast.dump(f.frozen_parse(F)) == ast.dump(ast.parse(F)), file=sys.stderr)
