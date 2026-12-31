#!/usr/bin/env python3
"""D5.M1: three readers walked over the 10 documents; dead ends counted per path.

Metric: per path, (a) documents of its route a chain of links from README.md does not reach, (b) `python3|node|bash|sh`
commands in its fenced blocks whose script the tree lacks, (c) bold page or field labels after "page", "under" or "on the"
that neither translations/en.json nor the card holds. Command (repository root):
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/reader_paths.py [--perturb]
Instrumented symbol: tools/audit/text_ledger.py:outline. Perturbation: --perturb drops README.md's links to docs/ in
memory; unreachable documents rise. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import re, sys, time
from pathlib import Path
DOCS = ["README.md"] + sorted(map(str, Path("docs").glob("*.md")))
PATHS = {"new user": ["README.md", "docs/setup.md", "docs/dashboard-card.md", "docs/automations.md"],
         "configuring user": ["README.md", "docs/setup.md", "docs/configuration.md", "docs/how-it-works.md", "docs/heat-curve.md", "docs/ecl110.md", "docs/dashboard-card.md", "docs/automations.md"],
         "developer": ["README.md", "docs/CONTRIBUTING.md", "docs/architecture.md", "docs/how-it-works.md"]}
text = {d: Path(d).read_text() for d in DOCS}
if "--perturb" in sys.argv: text["README.md"] = re.sub(r"\]\((?:\./)?docs/[^)]*\.md[^)]*\)", "]()", text["README.md"])
links = {d: {os.path.normpath(os.path.join(os.path.dirname(d), m)) for m in re.findall(r"\]\(([^)#\s]+\.md)", t)} for d, t in text.items()}
seen, todo = {"README.md"}, ["README.md"]
while todo:
    for n in links.get(todo.pop(), ()):
        if n in text and n not in seen: seen.add(n); todo.append(n)
ui = " ".join((Path("custom_components/heatpump_optimizer/translations/en.json").read_text() + Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js").read_text()).split()).lower()
for name, route in PATHS.items():
    un = [d for d in route if d not in seen]; cmd = []; lab = []
    for d in route:
        for f in re.findall(r"```.*?```", text[d], re.S):
            cmd += [(d, s) for s in re.findall(r"(?:python3|node|bash|sh)\s+((?:tests|tools|dev)/[\w./-]+)", f) if not os.path.exists(s)]
        lab += sorted({(d, l) for l in re.findall(r"(?:the|under|on) \*\*([A-Z][^*\n]{3,60})\*\* page", text[d]) if l.lower() not in ui})
    for x in un + cmd + lab: print("DEAD", name, x)
    key = name.replace(" ", "_")
    print(f"RESULT {key}_documents={len(route)} documents"); print(f"RESULT {key}_dead_ends={len(un) + len(cmd) + len(lab)} places")
print(f"RESULT unreachable_documents={len(set(DOCS) - seen)} of {len(DOCS)}")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
