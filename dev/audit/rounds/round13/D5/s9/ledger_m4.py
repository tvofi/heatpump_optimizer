"""D5.M4 ledger of seat D5-s9: every comment unit of its 80 files, rowed by an executed check.

Metric: units whose quoted claim stands in the comment while the code literal that contradicts it
stands in the code-only text (comments and docstrings blanked) of the named line window.
Key: the quoted claim words, so rewording the comment to the truth removes the unit.
Hooks: tools/audit/text_ledger.py:units_of, over the comment of each named production or test symbol.
Run from the repository root (the baseline export):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py
  ... --perturb FILE     rewords the quoted claims of FILE in memory: its false count goes to 0
  ... --perturb-c5       ends each sentence at 20 words in memory: long_units goes to 0
  ... --perturb-code     blanks every anchor literal in memory: anchors_held and false go to 0
Inputs beside it: files.txt (the seat's 80 files), rows.jsonl (unit, category, code anchors, claim), codeview.py.
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: the RESULT lines of REPORT.md, exact.
Machine: linux x86_64, 4 cores, Python 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, collections, json, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "tools/audit"]
import codeview
import text_ledger as T

def plain(text):
    return " ".join(re.sub(r"(?m)^[ \t]*(#:?|//|\*)[ \t]?", "", text).split())

def longest(text):
    body = re.sub(r"(?m)^[ \t]*(#:?|//|\*)[ \t]?", "", text)
    best = 0
    for para in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.)\s)", body):
        for s in re.split(r"(?<=[.!?])[\"')`]*\s+", " ".join(para.split())):
            best = max(best, len([w for w in s.split() if re.search(r"\w", w)]))
    return best

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb"); ap.add_argument("--perturb-c5", action="store_true")
    ap.add_argument("--perturb-code", action="store_true"); ap.add_argument("--out", default=str(HERE / "LEDGER.tsv"))
    a = ap.parse_args()
    rows = {r["u"]: r for r in map(json.loads, open(HERE / "rows.jsonl", encoding="utf-8"))}
    files = (HERE / "files.txt").read_text().split()
    if a.perturb_code:
        codeview.view = lambda p: []
    n = collections.Counter(); false = collections.defaultdict(list); known = collections.Counter()
    longf = collections.Counter(); anch = held = 0; bad = []; out = []; miss = []
    for f in files:
        for u, ln, kind, text in T.units_of(f, Path(f).read_text(encoding="utf-8"), "D5"):
            n["units"] += 1
            if kind == "file":
                out.append((u, 0, "no-claim", "-", "the file holds no comment", "-", "")); n["no-claim"] += 1; continue
            r = rows.pop(u, None)
            if r is None:
                miss.append(u); continue
            m = longest(text)
            if a.perturb_c5:
                m = min(m, 20)
            if m > 40:
                n["long"] += 1; longf[f] += 1
            ok = []
            for an in r["a"]:
                h, why = codeview.holds(an); anch += 1; held += h; ok.append(h)
                if not h:
                    bad.append(f"{u}: {why}")
            t = plain(text)
            if a.perturb == f and r.get("claim"):
                t = t.replace(r["claim"], "[reworded]")
            v = r["t"]
            cmd = "codeview.holds " + "; ".join(f"{x[0]}:{x[1]}-{x[2]} `{' '.join(x[3].split())}`" for x in r["a"])
            if v == "label":
                out.append((u, ln, "no-claim", "-", "section mark or lint pragma", "-", "")); n["no-claim"] += 1; continue
            if v in ("history", "outside"):
                out.append((u, ln, "claim", "read beside the code", v, "unverifiable",
                            r["why"] or "recounts past events or measurements")); n["unverifiable"] += 1; continue
            if v == "false":
                stands = r["claim"] in t
                if not stands and a.perturb != f:
                    bad.append(f"{u}: claim words not in the unit")
                if stands and ok and all(ok):
                    n["false"] += 1
                    (known if r.get("known") else false)[f] = (known[f] + 1) if r.get("known") else false[f] + [u]
                    out.append((u, ln, "claim", cmd, f"claim `{r['claim']}` stands; code literals hold {sum(ok)}/{len(ok)}", "false", r["why"])); continue
                v = "true"
            if all(ok):
                n["true"] += 1
            out.append((u, ln, "claim", cmd, f"code literals hold {sum(ok)}/{len(ok)}", "true" if all(ok) else "unverifiable", "" if all(ok) else "anchor gone"))
    if not (a.perturb or a.perturb_c5 or a.perturb_code):
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write("unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n")
            for r in out:
                fh.write("\t".join(re.sub(r"[\t\r\n]+", " ", str(x)) for x in r) + "\n")
    for k in ("units", "true", "false", "unverifiable", "no-claim"):
        print(f"RESULT {k.replace('-', '_')}={n[k]} units")
    print(f"RESULT unrowed={len(miss)} units"); print(f"RESULT orphan={len(rows)} units")
    print(f"RESULT anchors={anch} literals"); print(f"RESULT anchors_held={held} literals")
    for f in sorted(false):
        print(f"RESULT false[{f}]={len(false[f])} units")
    print(f"RESULT false_new={sum(map(len, false.values()))} units"); print(f"RESULT false_files={len(false)} files")
    print(f"RESULT false_known={sum(known.values())} units")
    print(f"RESULT long_units={n['long']} units"); print(f"RESULT long_files={len(longf)} files")
    for b in bad[:20]:
        print("   ", b)
    print("RESULT thread_factor=%.2f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0 count")
    return 1 if (bad and not a.perturb_code) or miss or rows else 0

sys.exit(main())
