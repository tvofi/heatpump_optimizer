"""Class each statement of a --emit-prelude output against the extraction set.

  import    an import line (or `x = importlib.import_module(...)`): a seam script re-imports it;
  plant     every name it binds is in the extraction JSON's names: `from plants import` after;
  patch     an attribute store on a module alias (`_pa.x = v`): the instrument reads it as a
            binding of the alias; after the wrapper it is not a top-level statement at all;
  copy      anything else: a move of this span would still copy it.
usage: python3 prelude_census.py EXTRACTION.json PRELUDE... 
"""
import ast
import json
import sys

moved = set(json.loads(open(sys.argv[1]).read())["names"])
for p in sys.argv[2:]:
    tally, copy = {"import": 0, "plant": 0, "patch": 0, "copy": 0}, []
    for n in ast.parse(open(p).read()).body:
        if isinstance(n, (ast.Import, ast.ImportFrom)) or (
                isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                and ast.unparse(n.value.func) in ("importlib.import_module", "__import__")):
            k = "import"
        elif isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)) and all(
                isinstance(t, ast.Attribute) for t in (n.targets if isinstance(n, ast.Assign) else [n.target])):
            k = "patch"
        else:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                b = {n.name}
            else:
                ts = n.targets if isinstance(n, ast.Assign) else [getattr(n, "target", None)]
                b = {x.id for t in ts if t is not None for x in ast.walk(t) if isinstance(x, ast.Name)}
            k = "plant" if b and b <= moved else "copy"
            if k == "copy":
                copy.append(",".join(sorted(b)) or ast.unparse(n)[:40])
        tally[k] += 1
    print(f"{p.rsplit('/', 1)[-1]:32s} " + " ".join(f"{k}={v}" for k, v in tally.items()) + (f"  copy: {' '.join(copy)}" if copy else ""))
