"""Sweep every dev/audit/rca/**/*.md for the three elements defect-root-cause.md owes:
a cause, a process state (a)-(d), and a countermeasure or a recorded refusal.
Also extract backticked repo paths the record names and check each exists at the tree.
usage: python3 -I rca_shape.py <tree> [--paths]"""
import os, re, sys, glob
root = sys.argv[1]
CAUSE = re.compile(r"\bcause\b|root[- ]cause", re.I)
STATE = re.compile(r"\((?:state\s*)?[abcd]\)|\bstate\s*\(?[abcd]\)?(?![\w])|\bstate[s]?\s*[:=]\s*\(?[abcd]\b|\(a\)\s*[-\u2013]\s*\(d\)", re.I)
CM = re.compile(r"countermeasure|no countermeasure|build[s]? nothing|refus|barrier", re.I)
PATH = re.compile(r"`((?:tools|tests|dev|\.github|\.claude|custom_components|docs)/[A-Za-z0-9_./-]+?\.(?:py|mjs|js|sh|yml|json|md))(?::\d+)?[`\s]")
rows = []; missing = {}
for f in sorted(glob.glob(os.path.join(root, "dev/audit/rca/**/*.md"), recursive=True)):
    t = open(f, encoding="utf-8").read(); rel = os.path.relpath(f, root)
    c, s, m = bool(CAUSE.search(t)), bool(STATE.search(t)), bool(CM.search(t))
    rows.append((rel, c, s, m))
    for p in set(PATH.findall(t + " ")):
        if not os.path.exists(os.path.join(root, p)):
            missing.setdefault(rel, []).append(p)
for rel, c, s, m in rows:
    print(f"REC\t{rel}\tcause={int(c)}\tstate={int(s)}\tcountermeasure={int(m)}")
for rel, ps in sorted(missing.items()):
    for p in sorted(ps): print(f"MISSINGPATH\t{rel}\t{p}")
n = len(rows)
print(f"RESULT records={n} no_cause={sum(not r[1] for r in rows)} no_state={sum(not r[2] for r in rows)} "
      f"no_countermeasure={sum(not r[3] for r in rows)} all_three={sum(all(r[1:]) for r in rows)} "
      f"records_citing_missing_path={len(missing)} missing_paths={sum(len(v) for v in missing.values())}")
