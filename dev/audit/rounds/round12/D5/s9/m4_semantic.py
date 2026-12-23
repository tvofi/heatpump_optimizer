#!/usr/bin/env python3
"""D5-s9 M4 per-unit truth check (criterion C1), and the TSV ledger text_ledger.py check reads.

Metric: per file, units whose stated claim the code contradicts; each claim unit carries code anchors
("has"/"absent") executed against the tree with comments and docstrings removed.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_semantic.py [--ledger OUT] [ROWS.jsonl...]
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce, Linux x86_64, 4 CPUs. Expected: see REPORT.md; exact.
Key of the count: anchors found in the code tokens, never in a comment. A false row's anchors show the
code that contradicts the unit, so correcting either the unit's text or that code moves the count.
adjudicated.json holds the units the seat's second reading moved from false/stale to unverifiable, with why.
Row: {"u": unit id, "kind": claim|no-claim, "checks": [{"file","has"|"absent","at":[a,b]?}], "verdict", "truth", "crit"}
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import argparse, functools, glob, io, json, sys, time, tokenize
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger as T

HERE = Path(__file__).parent
FILES = ["tests/entities.py", "tests/nightly_ha.py", "tests/plant_cells.py", "tests/plants.py"]


@functools.lru_cache(None)
def code_lines(path):
    """The file's lines with comments and docstrings blanked (Python); other files as they are."""
    s = T.read(".", path)
    if not s:
        return None
    lines = s.split("\n")
    if path.endswith(".py"):
        docs = {l for l, k, _ in T.py_units(s, "D5") if k == "docstring"}
        for t in tokenize.generate_tokens(io.StringIO(s).readline):
            (a, c), (b, d) = t.start, t.end
            if t.type == tokenize.COMMENT:
                lines[a - 1] = lines[a - 1][:c]
            elif t.type == tokenize.STRING and a in docs and not lines[a - 1][:c].strip():
                for i in range(a - 1, b):
                    lines[i] = ""
    return lines


@functools.lru_cache(None)
def norm(path, a, b):
    ls = code_lines(path)
    return None if ls is None else " ".join("\n".join(ls[a:b]).split())


def run(c):
    """True when the anchor holds; None when the file is missing or the anchor is empty."""
    a, b = c.get("at") or (1, 10**9)
    t = norm(c["file"], max(a - 1, 0), b)
    want = " ".join(str(c.get("has") or c.get("absent") or "").split())
    if t is None or len(want) < 3:
        return None
    return (want in t) == ("has" in c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rows", nargs="*")
    ap.add_argument("--ledger")
    ap.add_argument("--units", help="only require the ids listed in this file, one per line")
    a = ap.parse_args()
    t0, c0 = time.thread_time(), time.process_time()
    rows = {}
    for p in a.rows or sorted(glob.glob(str(HERE / "rows" / "*.jsonl"))):
        for n, l in enumerate(Path(p).read_text().splitlines(), 1):
            if l.strip():
                try:
                    r = json.loads(l); rows[r["u"]] = r
                except (ValueError, KeyError) as e:
                    print(f"BAD {p}:{n} {e}")
    moved = json.loads((HERE / "adjudicated.json").read_text()) if (HERE / "adjudicated.json").exists() else {}
    for uid, why in moved.items():
        if uid in rows:
            rows[uid].update(verdict="unverifiable", truth=why)
    need = {l.rstrip("\n").split("\t")[0] for l in open(a.units)} if a.units else None
    out, bad = ["\t".join(T.HEADER)], 0
    for f in FILES:
        n = dict.fromkeys(("claim", "true", "false", "stale", "unverifiable", "no-claim", "unrowed", "failed"), 0)
        for uid, line, _k, _t in T.units_of(f, T.read(".", f), "D5"):
            if need is not None and uid not in need:
                continue
            r = rows.get(uid)
            if r is None:
                n["unrowed"] += 1; continue
            if r.get("kind") == "no-claim":
                n["no-claim"] += 1
                out.append("\t".join([uid, str(line), "no-claim", "", "", "-", ""])); continue
            cs, v = r.get("checks") or [], r.get("verdict")
            res = [run(c) for c in cs]
            ok = bool(res) and all(x is True for x in res)
            if v != "unverifiable" and not ok:
                n["failed"] += 1; bad += 1
                print(f"FAILED {uid} line {line} verdict={v} " + json.dumps([c for c, x in zip(cs, res) if x is not True])[:300])
                v = "unverifiable"
            n["claim"] += 1; n[v if v in T.VERDICTS else "unverifiable"] += 1
            cmd = "m4_semantic.py " + "; ".join(f"{'has' if 'has' in c else 'absent'} {c['file']}{c.get('at') or ''} {str(c.get('has') or c.get('absent'))[:80]!r}" for c in cs)
            out.append("\t".join(" ".join(str(x).split()) or "" for x in
                [uid, line, "claim", cmd, f"{sum(x is True for x in res)}/{len(res)} anchors hold", v,
                 r.get("truth") or ("" if v == "true" else "no executed check settles it")]))
        print(f"RESULT contradicted[{f}]={n['false'] + n['stale']} units")
        for k, x in n.items():
            print(f"RESULT {k}[{f}]={x} units")
    if a.ledger:
        Path(a.ledger).write_text("\n".join(out) + "\n")
    print(f"RESULT thread_factor={(time.process_time()-c0)/max(time.thread_time()-t0,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    with open("/proc/vmstat") as h:
        print(f"RESULT swapins={sum(int(l.split()[1]) for l in h if l.startswith('pswpin'))} count (since boot)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
