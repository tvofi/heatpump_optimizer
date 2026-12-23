#!/usr/bin/env python3
"""D5-s5 M4 ledger: every comment unit of the 18 files in round-12 scope, judged by driving the code it sits on.

Metric: false units = units whose check (checks/part_*.py) drives the production symbol the unit describes and gets a result the
unit's text contradicts. Key: the value the production function, script or parsed source delivers, never the comment's own text.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/ledger_m4.py [--out ledger_m4.tsv] [--only FILE-SUBSTRING]
Then: python3 tools/audit/text_ledger.py check --dim D5 <ledger_m4.tsv> --plant <the 18 files>.
Expected: see REPORT.md. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, Linux x86_64 container.
Instrumented symbol: per finding; each row's `command` names the symbol its check drives.
Perturbation: per finding, the one-line edit that makes the code do what the unit says (or the unit say what the code does).
"""
import importlib, os, re, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "checks")]
PARTS = sorted(p.stem for p in (HERE / "checks").glob("part_*.py"))
only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""


def run_part(name):
    from common import ROWS
    importlib.import_module(name)
    out = {}
    for uid, (kind, fn, what, truth, crit) in ROWS.items():
        if only not in uid:
            continue
        if kind == "no-claim":
            out[uid] = (kind, what, "-", "-", "", crit); continue
        try:
            ok, res = fn()
        except Exception as e:  # a crashed check is reported, never read as true
            ok, res = "ERROR", f"{type(e).__name__}: {e}"
        v = {True: "true", False: "false", None: "unverifiable"}.get(ok, "ERROR")
        out[uid] = (kind, what, str(res), v, "" if v == "true" else truth or res, crit)
    return out, time.process_time() / max(time.thread_time(), 1e-9)


if __name__ == "__main__":
    os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
    from common import UNITS
    rows, tf = {}, 0.0
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex:
        for r, t in ex.map(run_part, PARTS):
            rows.update(r); tf = max(tf, t)
    clean = lambda s: re.sub(r"/tmp/[\w.-]+", "<tmp>", " ".join(str(s).split()))
    lines = ["\t".join(("unit", "line", "kind", "command", "result", "verdict", "truth"))]
    n = {}
    for uid, line, _k, _t in UNITS:
        if only not in uid:
            continue
        kind, what, res, v, truth, crit = rows.get(uid, ("claim", "", "", "UNROWED", "", ""))
        n[v] = n.get(v, 0) + 1
        lines.append("\t".join(clean(x) for x in (uid, line, kind, what, res, v, truth)))
        if v in ("false", "ERROR", "UNROWED", "unverifiable"):
            print(v, crit, uid, line, clean(res)[:200], sep="\t")
    if "--out" in sys.argv:
        Path(sys.argv[sys.argv.index("--out") + 1]).write_text("\n".join(lines) + "\n")
    for k in ("true", "false", "unverifiable", "-", "ERROR", "UNROWED"):
        print(f"RESULT {'no_claim' if k == '-' else k.lower()}={n.get(k, 0)} units")
    per = {}
    for l in lines[1:]:
        c = l.split("\t"); per[c[0].split("#")[0]] = per.get(c[0].split("#")[0], 0) + (c[5] == "false")
    for f, k in per.items():
        if k:
            print(f"RESULT false[{f}]={k} units")
    print(f"RESULT thread_factor={tf:.2f}")
    print("RESULT load1=" + open("/proc/loadavg").read().split()[0])
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
