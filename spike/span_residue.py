"""What a span moved to a seam script would still have to copy, before and after the extraction.

For each target span: the names it reads (case_select.static_effects, with the
module-level function effects of every earlier span) that an earlier span of
tests/features.py binds. Each is classed:
  import   every earlier binding is an import: a seam script re-imports it;
  plant    the extraction moves its binding (names in the extraction JSON);
  copy     bound by a test statement in an earlier span: a move would copy it.
usage: PYTHONPATH=tests/hastub python3 span_residue.py REPO EXTRACTION.json [TITLE-REGEX]
"""
import ast
import json
import re
import sys
from pathlib import Path

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo / "tests"))
import case_select as cs  # noqa: E402

moved = set(json.loads(Path(sys.argv[2]).read_text())["names"])
pat = re.compile(sys.argv[3] if len(sys.argv) > 3 else
                 r"^(pump-duty arbiter|R11-SEAM-actuation-release|R11-OWNER-FROST-HOLD|R11-OUTSIDE-HONEST|"
                 r"R11-OUTSIDE-START-APPROACH|R10-DRAW-MAP-EVIDENCE part B|R10-PROD-RESIDUE-PINS)")
src = (repo / "tests/features.py").read_text()
tree = ast.parse(src)
header, _, spans, tail = cs.split(src, tree)
aliases = cs._aliases(tree)
funcs = {}
cs.static_effects(header, aliases, funcs)
hdr_def, hdr_mut, _ = cs.static_effects(header, aliases, {})
binders = {n: [("<header>", True)] for n in hdr_def | hdr_mut}
for n in tree.body[:0]:
    pass


def import_names(stmts):
    out = set()
    for st in stmts:
        if isinstance(st, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name).split(".")[0] for a in st.names}
    return out


for s in spans:
    definite, muts, reads = cs.static_effects(s.stmts, aliases, funcs)
    if pat.search(s.id):
        cls = {"import": set(), "plant": set(), "copy": {}}
        for n in sorted(reads):
            bs = binders.get(n)
            if not bs:
                continue
            if all(isimp for _, isimp in bs):
                cls["import"].add(n)
            elif n in moved:
                cls["plant"].add(n)
            else:
                for sid, isimp in bs:
                    if not isimp:
                        cls["copy"].setdefault(n, set()).add(sid)
        before_copy = len(cls["plant"]) + len(cls["copy"])
        spans_after = {sid for v in cls["copy"].values() for sid in v}
        spans_before = spans_after | {sid for n in cls["plant"] for sid, isimp in binders[n] if not isimp}
        print(f"\n{s.id[:100]}\n  reads bound earlier: import={len(cls['import'])} "
              f"names to copy before={before_copy} (from {len(spans_before)} spans) "
              f"after={len(cls['copy'])} (from {len(spans_after)} spans)")
        print("  still to copy after: " + ", ".join(f"{n}" for n in sorted(cls["copy"])))
    imps = import_names(s.stmts)
    for n in definite:
        binders[n] = [(s.id, n in imps)]
    for n in muts:
        binders.setdefault(n, []).append((s.id, n in imps))
