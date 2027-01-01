#!/usr/bin/env python3
"""HEAD check of the external links in seat D6-s7's files (this repository's own pages and slsa.dev).

Metric: links whose final answer is not 200. Command: python3 link_heads.py OUT.tsv URLS.json
Expected: not_ok=0, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Resumes from OUT.tsv.
Machine: linux x86_64 container, 4 CPUs.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
out = sys.argv[1]
done = {l.split("\t")[0] for l in open(out)} if os.path.exists(out) else set()
urls = [u for u in json.load(open(sys.argv[2])) if u not in done and (u == "https://slsa.dev" or u.startswith("https://github.com/tvofi/heatpump_optimizer/"))]


def head(u):
    for _ in range(3):
        p = subprocess.run(["curl", "-sS", "-o", "/dev/null", "-I", "-L", "-m", "25", "-w", "%{http_code}\t%{url_effective}", u], capture_output=True, text=True)
        if p.stdout[:3] in ("200", "404"):
            break
        subprocess.run(["sleep", "5"])
    return u + "\t" + (p.stdout or "000\t" + p.stderr.strip()[:80])


with open(out, "a") as f, ThreadPoolExecutor(3) as ex:
    for r in ex.map(head, urls):
        f.write(r + "\n"); f.flush(); print(r, flush=True)
rows = [l.rstrip("\n").split("\t") for l in open(out)]
print(f"RESULT links={len(rows)} links\nRESULT not_ok={sum(r[1] != '200' for r in rows)} links")
