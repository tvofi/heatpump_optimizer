#!/usr/bin/env python3
"""D5-s6 ledger: one verdict per D5 comment unit, each `true` row backed by a re-executed code anchor.

Metric: anchors_matched = `true` rows of anchors.jsonl whose regex matches the named production file with
comments and docstrings blanked. A true row says its anchor (the code that makes the main claim true) is there;
it does not say every sentence of a long unit was executed.
Run (repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/ledger_anchors.py          re-run the anchors
  ... --write     also write LEDGER.tsv (text_ledger.py's format)
  ... --perturb   the anchors read against the next cell file instead of their own: the count must fall
Expected: EXPECT.json, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Counts only. Linux x86_64.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import collections, json, re, sys, time
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from comment_truth import code


def main():
    t0, c0 = time.process_time(), time.thread_time()
    rows = [json.loads(l) for l in (HERE / "anchors.jsonl").read_text().splitlines()]
    files = sorted({r["unit"].split("#")[0] for r in rows})
    nxt = dict(zip(files, files[1:] + files[:1]))
    cache, ok, bad, out = {}, 0, [], ["\t".join(("unit", "line", "kind", "command", "result", "verdict", "truth"))]
    v = collections.Counter(r["verdict"] for r in rows)
    for r in rows:
        own = r["unit"].split("#")[0]
        f = nxt[own] if "--perturb" in sys.argv else r.get("file", own)
        res = ""
        if r["verdict"] in ("true",):
            if f not in cache:
                cache[f] = code(f)
            m = re.search(r["anchor"], cache[f], re.M)
            ok += bool(m)
            if not m:
                bad.append(r["unit"])
            res = f"{f}:{cache[f][:m.start()].count(chr(10)) + 1}" if m else "NO MATCH"
        cl = lambda s: " ".join(str(s).split())
        if r["verdict"] == "no-claim":
            out.append("\t".join((r["unit"], str(r["line"]), "no-claim", "-", "-", "-", "")))
        elif r["verdict"] == "true":
            out.append("\t".join((r["unit"], str(r["line"]), "claim", "anchor: " + cl(r["anchor"]), "matches at " + res, "true", "")))
        else:
            cmd = "comment_truth.py" if r["verdict"] == "false" else "read beside the code"
            out.append("\t".join((r["unit"], str(r["line"]), "claim", cmd, cl(r["truth"])[:300], r["verdict"], cl(r["truth"])[:400])))
    if "--write" in sys.argv:
        (HERE / "LEDGER.tsv").write_text("\n".join(out) + "\n")
    print(f"RESULT units={len(rows)} units")
    for k in sorted(v):
        print(f"RESULT verdict[{k}]={v[k]} units")
    print(f"RESULT anchors_matched={ok} units of {v['true']}")
    if "--perturb" not in sys.argv:
        for b in bad:
            print("NOMATCH", b)
    cpu, th = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={cpu / th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))
    return 1 if bad and "--perturb" not in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
