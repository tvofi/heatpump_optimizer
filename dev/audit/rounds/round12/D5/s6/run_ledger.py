"""D5-s6 M4/M3 runner: one executed check per comment/docstring unit of the seat's seven round-12 files.

Metric: units of `text_ledger.py units --dim D5` whose claim an executed check of the code beneath contradicts (C1/C2),
        plus units over C5's 40-word sentence and units judged C3 (restatement) or C4 (history over half).
Key: the check of the unit id; each check drives or parses the production module, never another comment.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py [--file SUBSTR] [--only UNIT]
      (from the export root; writes ledger.tsv and detail.tsv beside itself on a whole run)
Expected: see REPORT.md; exact counts. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Machine: linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, importlib, re, sys, time, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
FILES = ["tools/audit/carry_audit.py", "tools/audit/check_scopes.py", "tools/audit/seat/plan_page.py",
         "tools/audit/seat/plan_phases.py", "tools/audit/seat/roster_lib.py", "tools/ci/shards.py",
         "tools/merge/ledger_merge.py"]
sys.path[:0] = [str(HERE), str(ROOT / "tools/audit"), str(ROOT / "tools/audit/seat"), str(ROOT / "tools/ci"),
                str(ROOT / "tools/merge")]
sys.dont_write_bytecode = True
import text_ledger

HEADER = "unit\tline\tkind\tcommand\tresult\tverdict\ttruth"


def load_units(files=FILES):
    return [(f, u, ln, kind, text) for f in files
            for u, ln, kind, text in text_ledger.units_of(f, (ROOT / f).read_text(), "D5")]


def long_sentences(text):
    """Word counts of the sentences over C5's 40; an indented usage or table block is not a sentence."""
    paras, cur = [], []
    for raw in text.splitlines():
        l = re.sub(r"^\s*#+ ?", "", raw) if raw.lstrip().startswith("#") else raw
        if not l.strip() or re.match(r"^\s*(python3|bash|node|\$|[-*|]|\d+\.) ?", l):
            paras.append(" ".join(cur)); cur = [re.sub(r"^\s*([-*|]|\d+\.) ?", "", l)] if l.strip() and not re.match(r"^\s*(python3|bash|node|\$)", l) else []
        else:
            cur.append(l.strip())
    paras.append(" ".join(cur))
    return [n for p in paras for s in re.split(r"(?<=[.!?;])\s+(?=[A-Z`\"'(])", p) if (n := len(s.split())) > 40]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--file", default=""); ap.add_argument("--only", default="")
    a = ap.parse_args()
    t0 = time.process_time(), time.thread_time()
    checks = {}
    for p in sorted((HERE / "checks").glob("c_*.py")):
        m = importlib.import_module("checks." + p.stem)
        for k, v in m.CHECKS.items():
            assert k not in checks, f"{k} checked twice"
            checks[k] = v
    rows, detail, tot = [], [], dict(units=0, claims=0, true=0, false=0, unchecked=0, error=0, C3=0, C4=0, C5=0)
    per = {}
    for f, u, ln, kind, text in load_units():
        if a.file not in f or a.only not in u:
            continue
        tot["units"] += 1
        c = checks.get(u)
        c5 = long_sentences(text)
        flags = set(c.get("flags", ())) if c else set()
        if c5: flags.add("C5")
        for x in ("C3", "C4", "C5"): tot[x] += x in flags
        cmd = f"python3 dev/audit/rounds/round12/D5/s6/run_ledger.py --only {u}"
        if c is None:
            tot["unchecked"] += 1; res, ver, truth, k = "no check", "unverifiable", "not examined", "claim"
        elif c.get("noclaim"):
            res, ver, truth, k = c["noclaim"], "-", "", "no-claim"
        else:
            k = "claim"; tot["claims"] += 1
            try:
                res = str(c["check"]()); ver, truth = "true", ""; tot["true"] += 1
            except AssertionError as e:
                res = "contradicted: " + (str(e) or "assert"); ver, truth = "false", c.get("truth") or str(e); tot["false"] += 1
            except Exception as e:
                res = f"ERROR {type(e).__name__}: {e}"; ver, truth = "unverifiable", res; tot["error"] += 1
                if a.only: traceback.print_exc()
        clean = lambda s: re.sub(r"\s+", " ", str(s)).strip()[:300]
        rows.append("\t".join([u, str(ln), k, cmd, clean(res), ver, clean(truth)]))
        detail.append("\t".join([u, str(ln), kind, ver, ",".join(sorted(flags)) or "-", str(c5), clean((c or {}).get("why", ""))]))
        s = per.setdefault(f, dict(units=0, false=0, C3=0, C4=0, C5=0)); s["units"] += 1; s["false"] += ver == "false"
        for x in ("C3", "C4", "C5"): s[x] += x in flags
        if a.file or a.only or ver in ("false",) or res.startswith("ERROR"):
            if a.only or ver == "false" or res.startswith("ERROR") or c is None: print(ver.upper(), u, ln, clean(res))
    if not a.file and not a.only:
        (HERE / "ledger.tsv").write_text(HEADER + "\n" + "\n".join(rows) + "\n")
        (HERE / "detail.tsv").write_text("unit\tline\tkind\tverdict\tflags\tlong_sentences\twhy\n" + "\n".join(detail) + "\n")
    for f, s in per.items(): print("RESULT", f, " ".join(f"{k}={v}" for k, v in s.items()))
    for k, v in tot.items(): print(f"RESULT {k}={v} units")
    p, t = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={p / max(t, 1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={dict(l.split() for l in open('/proc/vmstat')).get('pswpin')}")


if __name__ == "__main__":
    main()
