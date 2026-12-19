#!/usr/bin/env python3
"""C1: the red-team 'combined' attempt scripts list, in their docstring, the attempts
they chain; count docstring-listed attempt numbers the script's run tuple does not run
(and run attempts the docstring omits). usage: combined_doc.py ROOT [FILE...]"""
import ast, re, sys
root = sys.argv[1]
files = sys.argv[2:] or ["tools/audit/archscore/planted/redteam/12b_combined_without_06.py"]
bad = 0
for f in files:
    tree = ast.parse(open(f"{root}/{f}").read())
    doc = ast.get_docstring(tree) or ""
    listed = set(re.findall(r"(?:^|[\s,:])(\d\d) \S", doc.split(":", 1)[1] if ":" in doc else doc))
    run = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Tuple) and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in n.elts) and n.elts:
            run |= {e.value[:2] for e in n.elts if re.match(r"\d\d_", e.value)}
    diff = sorted(listed ^ run)
    print(f"{f}: listed={sorted(listed)} run={sorted(run)} mismatch={diff}")
    bad += len(diff)
print(f"RESULT combined_doc_mismatch={bad}")
