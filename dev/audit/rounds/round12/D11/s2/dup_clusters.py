#!/usr/bin/env python3
"""Duplicated-mandate counter for D11 M3 duplication (round 12, seat D11-s2).

Metric: number of judged mandate clusters (dup_clusters.json, beside this script)
whose mandate is still stated in >= 2 policy files at the tree under --root; and
the number of those whose listed 'diverge' copies all still match (the copies
disagree, quoted in findings.jsonl).  A copy matches when its regex is found in
the file's whitespace-collapsed text.

Command (from worktree root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py [--finding F1] [--cluster ID] [--root .]
Count keys: RESULT duplicated_mandates=<n>  RESULT diverging_mandates=<n>  RESULT redundant_copies=<sum(copies-1)>  (+ one CLUSTER line each)
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, all clusters: duplicated_mandates=31, diverging_mandates=2, redundant_copies=40 (exact).
Machine: claude sandbox (linux). Reads only; writes nothing.
Perturbation: replace one copy of a cluster with a pointer to the other file -> that cluster drops out.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, re, sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--spec", default=str(Path(__file__).with_name("dup_clusters.json")))
    ap.add_argument("--finding")
    ap.add_argument("--cluster")
    a = ap.parse_args()
    spec = json.load(open(a.spec))["clusters"]
    cache, dup, div, n, red = {}, 0, 0, 0, 0
    for c in spec:
        if a.finding and c["finding"] != a.finding or a.cluster and c["id"] != a.cluster:
            continue
        n += 1
        hits = []
        for cp in c["copies"]:
            if cp["file"] not in cache:
                p = Path(a.root) / cp["file"]
                cache[cp["file"]] = " ".join(p.read_text(encoding="utf-8").split()) if p.exists() else ""
            if re.search(cp["re"], cache[cp["file"]]):
                hits.append(cp.get("key", cp["file"]))
        is_dup = len(hits) >= 2
        is_div = is_dup and bool(c.get("diverge")) and all(k in hits for k in c["diverge"])
        dup += is_dup
        red += max(0, len(hits) - 1)
        div += is_div
        print(f"CLUSTER {c['id']} finding={c['finding']} copies_present={len(hits)}/{len(c['copies'])} "
              f"duplicated={int(is_dup)} diverging={int(is_div)} :: {', '.join(hits)}")
    if n == 0:
        sys.exit("no cluster selected")
    print(f"RESULT clusters_checked={n} clusters")
    print(f"RESULT duplicated_mandates={dup} clusters")
    print(f"RESULT diverging_mandates={div} clusters")
    print(f"RESULT redundant_copies={red} copies")


if __name__ == "__main__":
    main()
