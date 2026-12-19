#!/usr/bin/env python3
"""M5_docs_owner -- doc paragraph and production owner of each module the train added.

Metric (one line): per M5 module, (a) words in the module docstring's first
paragraph, (b) docs/**/*.md files naming the module, (c) production modules
under custom_components/heatpump_optimizer that import it (AST, relative or
absolute import; a lazy string import counted when the importer calls
import_module). RESULT no_docstring / no_docs_mention / no_importer count the
modules failing each leg; thin_docstring counts docstrings under 20 words in all.
Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M5_docs_owner.py [--repo .]
Expected at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: modules=33, no_docstring=0,
no_docs_mention=0, no_importer=0, thin_docstring as printed (exact).
Machine: 4-vCPU Linux sandbox. Reads only. Exposure: reads docs/.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import glob
import re
from pathlib import Path

MODULES = ("approach arbiter_record assistant assistant_flow circulation comfort_floor "
           "cop_law dhw_approach dhw_charges dhw_start duty_ledger fabric_learning "
           "fault_hold fault_log flow_anchor flow_limit frost_hold heat_price "
           "hybrid_source learning_freeze number_restore process_plant pv_forecast "
           "room_history room_record room_source rooms scenario_offer scenario_savings "
           "settings_index slab_keep solve_gate valve_store").split()
ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
a = ap.parse_args()
R = Path(a.repo).resolve()
P = R / "custom_components/heatpump_optimizer"
imp = {m: set() for m in MODULES}
for f in P.rglob("*.py"):
    src = f.read_text()
    me = str(f.relative_to(P))[:-3].replace("/", ".")
    for n in ast.walk(ast.parse(src)):
        names = []
        if isinstance(n, ast.ImportFrom):
            if n.level >= 1 and n.module:
                names.append(n.module.split(".")[-1])
            if n.level >= 1 and not n.module:
                names += [x.name for x in n.names]
            if n.module and "heatpump_optimizer" in n.module:
                names += [n.module.split(".")[-1]] + [x.name for x in n.names]
        for x in names:
            if x in imp and x != me:
                imp[x].add(me)
    if "import_module" in src:
        for m in MODULES:
            if m != me and re.search(r"[\"']\.?%s[\"']" % m, src):
                imp[m].add(me)
docs = {d: Path(d).read_text() for d in glob.glob(str(R / "docs/**/*.md"), recursive=True)}
nd = nm = ni = thin = 0
for m in MODULES:
    ds = ast.get_docstring(ast.parse((P / f"{m}.py").read_text())) or ""
    para = ds.strip().split("\n\n")[0]
    hits = [d for d, t in docs.items() if re.search(r"\b%s(\.py)?\b" % m, t)]
    nd += not ds
    nm += not hits
    ni += not imp[m]
    thin += len(ds.split()) < 20
    print(f"{m:18} docstring_words={len(ds.split()):4} docs_files={len(hits):2} "
          f"importers={len(imp[m])} {','.join(sorted(imp[m]))}")
print(f"RESULT modules={len(MODULES)} modules")
print(f"RESULT no_docstring={nd} modules")
print(f"RESULT thin_docstring={thin} modules")
print(f"RESULT no_docs_mention={nm} modules")
print(f"RESULT no_importer={ni} modules")
print("RESULT thread_factor=1.00 (no timing)")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 (not measured)")
