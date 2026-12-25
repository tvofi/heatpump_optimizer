#!/usr/bin/env python3
"""Census of what a range adds to a set of modules, by syntax tree.

usage: census.py <old package dir> <new package dir> <module> [<module> ...]
Prints one TSV row per item: kind, module, line, enclosing qualname, moved, text.
kinds: def, class, const, cond. An item is ADDED when the old copy of the same module
has no such name (def/class/const) or no such condition text left to pair it with (cond, a multiset).
moved=1: the old PACKAGE has that name or condition text in another module, or in this one with
another qualname: relocated, not added. A cond row is every if/elif/ternary/while/comprehension
test; `topic` is the brief's list (layout, tank, zone, mode, language, fixture, learned state), else `-`.
"""
import ast, collections, pathlib, re, sys
TOPIC = [("tank", r"tank|dhw|buffer|wood|legionell|disinfect"), ("layout", r"layout|topology|valve|supply|circulat|flow_unit|indoor_unit|slab"),
         ("zone", r"zone|lower_floor|group|rooms?\b"), ("mode", r"mode|duty|MODE_|boost|away|comfort|block|sweep|experiment|sysid|silent|night|hold"),
         ("language", r"language|locale|translat"), ("fixture", r"stub|Mock|fixture|getattr\(|hasattr\("),
         ("learned", r"learn|sample|scale|loaded|restored|_unread|_kept|drift|freeze|frozen|record")]
def topic(t): return ",".join(k for k, r in TOPIC if re.search(r, t, re.I)) or "-"
def items(path):
    tree = ast.parse(path.read_text()); out = []
    def walk(node, q):
        for ch in ast.iter_child_nodes(node):
            q2 = q
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q2 = f"{q}.{ch.name}" if q else ch.name
                out.append(("class" if isinstance(ch, ast.ClassDef) else "def", ch.lineno, q2, q2))
            if not q and isinstance(ch, (ast.Assign, ast.AnnAssign)):
                for t in (ch.targets if isinstance(ch, ast.Assign) else [ch.target]):
                    if isinstance(t, ast.Name): out.append(("const", ch.lineno, t.id, t.id))
                    elif isinstance(t, ast.Tuple): out.extend(("const", ch.lineno, e.id, e.id) for e in t.elts if isinstance(e, ast.Name))
            tests = [ch.test] if isinstance(ch, (ast.If, ast.IfExp, ast.While)) else list(ch.ifs) if isinstance(ch, ast.comprehension) else []
            out.extend(("cond", t.lineno, q2, " ".join(ast.unparse(t).split())) for t in tests)
            walk(ch, q2)
    walk(tree, ""); return out
def main(old, new, mods):
    old, new = pathlib.Path(old), pathlib.Path(new); everywhere = collections.Counter(); names = set()
    for p in old.rglob("*.py"):
        for k, _, q, t in items(p):
            (everywhere.update([t]) if k == "cond" else names.add((k, t.rsplit(".", 1)[-1])))
    rows = []
    for m in mods:
        was = items(old / f"{m}.py") if (old / f"{m}.py").exists() else []
        left = collections.Counter(t for k, _, _, t in was if k == "cond"); had = {(k, t) for k, _, _, t in was if k != "cond"}
        for k, line, q, t in items(new / f"{m}.py"):
            if k == "cond":
                if left[t] > 0: left[t] -= 1; continue
                moved = everywhere[t] > 0 and t not in {x[3] for x in was}
            else:
                if (k, t) in had: continue
                moved = (k, t.rsplit(".", 1)[-1]) in names
            rows.append((k, m, line, q, int(moved), topic(t) if k == "cond" else "", t))
    return rows
if __name__ == "__main__":
    rows = main(sys.argv[1], sys.argv[2], sys.argv[3:])
    print("kind\tmodule\tline\tin\tmoved\ttopic\ttext")
    for r in rows: print(*r, sep="\t")
    c = collections.Counter((r[1], r[0], "moved" if r[4] else "added" if r[0] != "cond" or r[5] != "-" else "added-offtopic") for r in rows)
    for k, v in sorted(c.items()): print("#", *k, v, file=sys.stderr)
    print("# total rows", len(rows), file=sys.stderr)
