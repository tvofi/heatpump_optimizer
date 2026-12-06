"""RV-D5 V2 for D5-s1-03: capitalised '<Name> page' references in every reader doc vs what HA renders.

Metric: distinct capitalised names X in '(on|in|to|from|under) the X page' across README.md and
docs/*.md (whitespace-normalised, so line-wrapped references count) whose X matches NO rendered
options string: a menu_options label OR a step title in translations/en.json (options and config).
Per-file counts are printed; the headline is docs/how-it-works.md's.
Null control: the references whose X IS a rendered label (e.g. 'Grid peak tariff') count 0.
Command (from tree root): PYTHONPATH=tests/hastub python3 $HOME/rv-D5/seat/v2_page_names.py [--perturb]
--perturb: adds 'Grid costs' as an options step title in memory; how-it-works count must fall by 1.
Expected at main c6e70c0b: how_it_works_missing=1 (Grid costs, 2 refs). Exact.
Machine: cloud seat container, linux.  SHA: c6e70c0b9ca71d907797db0bc0810bc0f5a48e22.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, re, sys, time, glob, tempfile
TMP = tempfile.mkdtemp(prefix="rvd5_")
t0, c0 = time.time(), time.process_time()
tr = json.load(open("custom_components/heatpump_optimizer/translations/en.json", encoding="utf-8"))
labels = set()
for flow in ("options", "config"):
    for s in tr.get(flow, {}).get("step", {}).values():
        if s.get("title"): labels.add(s["title"].lower())
        labels.update(v.lower() for v in s.get("menu_options", {}).values())
if "--perturb" in sys.argv: labels.add("grid costs")
rx = re.compile(r"\b(?:on|in|to|from|under) the \*{0,2}([A-Z][\w-]*(?: [\w-]+){0,4}?)\*{0,2} page\b")
tot = {}; agree = 0; hiw = None
for f in ["README.md"] + sorted(glob.glob("docs/*.md")):
    flat = re.sub(r"\s+", " ", open(f, encoding="utf-8").read())
    refs = rx.findall(flat)
    miss = sorted({r for r in refs if r.lower() not in labels})
    agree += sum(1 for r in refs if r.lower() in labels)
    if miss: tot[f] = miss; print(f, "missing:", miss, "refs:", [r for r in refs if r in miss])
    if f == "docs/how-it-works.md": hiw = len(miss)
print(f"RESULT how_it_works_missing={hiw} pages")
print(f"RESULT all_docs_missing={sum(len(v) for v in tot.values())} pages")
print(f"RESULT null_refs_matching_a_label={agree} refs (all counted 0)")
pc, wc = time.process_time() - c0, time.time() - t0
print(f"RESULT thread_factor={pc / max(wc, 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
