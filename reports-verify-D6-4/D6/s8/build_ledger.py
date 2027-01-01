#!/usr/bin/env python3
"""Write LEDGER.tsv: one row per unit text_ledger.py prints for D6-s8, from evidence.tsv and claims.py's run.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/build_ledger.py   (from the repository root)"""
import csv, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = ["tests", "custom_components", "tools/audit", str(HERE)]
import claims, probes, text_ledger as tl

def main():
    run, out, n = probes.runner(False), [], {}
    for which, path in claims.FILES.items():
        by = {r["sha"]: r for r in csv.DictReader(open(HERE / "evidence.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE) if r["file"] == which}
        present, memo = {claims.sha(t) for t in claims.texts(which)}, {}
        for uid, line, kind, text in tl.units_of(path, Path(path).read_text(encoding="utf-8"), "D6"):
            r = by.get(claims.sha(text))
            if r is None: raise SystemExit(f"no evidence row for {uid}: {text[:80]}")
            if r["verdict"] == "-": row = [uid, line, "no-claim", "-", "-", "-", "-"]
            else:
                if r["sha"] not in memo: memo[r["sha"]] = claims.judge(r, present, run)
                v, res = memo[r["sha"]]
                if v in ("drift", "gone"): raise SystemExit(f"{uid}: {res}: {r['lit']}")
                cmd = f"claims.py {which} --unit {r['sha']}" + (f" ({r['probe']})" if r["probe"] else "")
                row = [uid, line, "claim", cmd, res, v, "" if v == "true" else (r["truth"] or r["note"])]
            out.append([" ".join(str(c).split()) for c in row]); n[(which, row[5])] = n.get((which, row[5]), 0) + 1
    with open(HERE / "LEDGER.tsv", "w", encoding="utf-8") as f:
        f.write("\t".join(tl.HEADER) + "\n"); f.writelines("\t".join(r) + "\n" for r in out)
    for k, v in sorted(n.items()): print(f"RESULT {k[0]}_{k[1]}={v} units")
if __name__ == "__main__": main()
