#!/usr/bin/env python3
"""D6.M2 catch-up, round 12: one executed check per claim of the documentation and user-visible text.

Metric: number of text units (tools/audit/text_ledger.py units --dim D6) whose stated value differs from the value the
production symbol delivers when driven. Key: the delivered value, never the sentence's own wording.
RUN (export root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/run.py [--only GROUP] [--out FILE]
--only GROUP runs checks/GROUP.py alone; --name FUNC runs one check. --perturb MODULE:NAME=VALUE swaps a production
constant in memory first: the checks reading it must flip.
Baseline: d8af6f3341834f62e33cd4fb592d1e2929ca4a17. Expected values: RESULT lines in run.out, exact.
Exit 1 when a check binds no unit (stale quote) or raises."""
import argparse, collections, importlib, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from pathlib import Path
import text_ledger

ap = argparse.ArgumentParser()
ap.add_argument("--only"); ap.add_argument("--name"); ap.add_argument("--out"); ap.add_argument("--perturb", action="append", default=[])
a = ap.parse_args()
os.chdir(lib.ROOT)
for spec in a.perturb:
    tgt, val = spec.split("=", 1); mod, name = tgt.split(":")
    m = importlib.import_module("heatpump_optimizer." + mod)
    assert hasattr(m, name), spec
    setattr(m, name, eval(val, {}))
c0, t0 = time.process_time(), time.thread_time()
mods = sorted(p.stem for p in (Path(lib.__file__).parent / "checks").glob("*.py") if not p.stem.startswith("_"))
sys.path.insert(0, str(Path(lib.__file__).parent / "checks"))
for m in mods:
    if a.only in (None, m):
        importlib.import_module(m)
norm = lambda s: " ".join(s.split())
cache, rows, bad = {}, [], 0
for c in lib.CHECKS:
    if a.name and not c["where"].endswith(":" + a.name):
        continue
    if c["file"] not in cache:
        cache[c["file"]] = [(u, ln, norm(t)) for u, ln, k, t in text_ledger.enumerate_units(".", [c["file"]], "D6")]
    hit = []
    for q in c["quotes"]:
        h = [(u, ln) for u, ln, t in cache[c["file"]] if norm(q) in t]
        if not h:
            print(f"UNBOUND {c['where']} {c['file']} :: {q[:90]}"); bad += 1
        hit += h
    try:
        got = c["fn"]()
    except Exception as e:
        print(f"ERROR {c['where']} {type(e).__name__}: {e}"[:300]); bad += 1; continue
    ok = got == c["expect"]
    if not ok:
        print(f"FALSE {c['where']} {c['file']}:{hit[0][1] if hit else '?'} states={c['expect']!r} delivered={got!r} [{c['symbol']}] :: {c['quotes'][0][:160]}")
    for u, ln in dict.fromkeys(hit):
        rows.append((u, ln, ok, c, got))
if a.out:
    with open(a.out, "w") as f:
        f.write("unit\tline\tcheck\tsymbol\tstates\tdelivered\tverdict\n")
        for u, ln, ok, c, got in rows:
            f.write("\t".join(norm(str(x)) for x in (u, ln, c["where"], c["symbol"], repr(c["expect"]), repr(got), "true" if ok else "false")) + "\n")
units = {r[0] for r in rows}; false = {r[0] for r in rows if not r[2]}
for f, n in sorted(collections.Counter(u.split("#")[0] for u in units).items()):
    print(f"FILE {f} examined={n} false={sum(1 for x in false if x.split('#')[0] == f)}")
print(f"RESULT checks={len({r[3]['where'] for r in rows})} count\nRESULT units_examined={len(units)} count\nRESULT units_false={len(false)} count\nRESULT broken_checks={bad} count")
swp = sum(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
print(f"RESULT thread_factor={(time.process_time()-c0)/max(time.thread_time()-t0,1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swp}")
sys.exit(1 if bad else 0)
