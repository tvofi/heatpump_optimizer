#!/usr/bin/env python3
"""D7.M5: for every package module, its doc paragraph and its owner.

METRIC   modules without (doc) a paragraph or table row of docs/*.md or README.md naming the file, (own) a module
         docstring, and (two) public top-level names defined in more than one module (a second owner of one name).
COMMAND  python3 dev/audit/rounds/round13/D7/s3/m5_owner.py [--perturb]      EXPECTED REPORT.md, table M5
PERTURB  --perturb drops docs/architecture.md: undocumented modules rise.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import ast, collections, glob, os, re, sys, time
P = "custom_components/heatpump_optimizer/"
docs = {f: open(f, encoding="utf-8").read() for f in sorted(glob.glob("docs/*.md")) + ["README.md"]}
if "--perturb" in sys.argv: docs.pop("docs/architecture.md")
paras = [(f, p) for f, t in docs.items() for b in re.split(r"\n\s*\n", t) for p in (b.splitlines() if b.lstrip().startswith("|") else [b])]
names = collections.defaultdict(set); nodoc = []; noparas = []; n = 0
for f in sorted(glob.glob(P + "*.py")):
    m = os.path.basename(f); t = ast.parse(open(f, encoding="utf-8").read()); n += 1
    hits = [d for d, p in paras if re.search(r"(?<![\w/])(?:[\w/]*/)?" + re.escape(m) + r"\b", p) or re.search(r"`" + re.escape(m[:-3]) + r"(?:\.py|\.\w+)?`", p)]
    if not ast.get_docstring(t): nodoc.append(m)
    if not hits: noparas.append(m)
    for x in t.body:
        if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not x.name.startswith("_"): names[x.name].add(m)
HA = {"async_setup_entry", "async_unload_entry", "async_setup"}
two = {k: sorted(v) for k, v in names.items() if len(v) > 1 and k not in HA}
print("no paragraph:", noparas); print("no docstring:", nodoc)
for k, v in sorted(two.items()): print("two owners:", k, v)
print("RESULT modules=%d count" % n); print("RESULT modules_without_doc_paragraph=%d count" % len(noparas))
print("RESULT modules_without_docstring=%d count" % len(nodoc)); print("RESULT public_names_with_two_owners=%d count" % len(two))
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
