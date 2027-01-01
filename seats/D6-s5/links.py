#!/usr/bin/env python3
"""metric: link targets in this seat's documents that do not resolve: relative paths and #anchors in the tree, and
external URLs by HTTP HEAD (redirects followed)
command: python3 dev/audit/rounds/round13/D6/s5/links.py [--offline]
expected: RESULT dead_relative=0, dead_external=0; developer.tibber.com (blocked on this box, answered 200 to the lead) and placeholders (<...>, {..}, O/R) are skipped
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, linux x86_64"""
import os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
files = sorted({l.split("#")[0] for l in open(Path(__file__).with_name("units.tsv")) if l.split("#")[0].endswith(".md")})
slug = lambda h: re.sub(r"[^\w\- ]", "", re.sub(r"[`*]|\[([^\]]*)\]\([^)]*\)", r"\1", h).strip().lower()).replace(" ", "-")
def heads(p):
    out, n, fence = set(), {}, False
    for l in p.read_text(encoding="utf-8").split("\n"):
        if l.startswith("```"): fence = not fence
        m = None if fence else re.match(r"#{1,6}\s+(.*)", l)
        if m:
            s = slug(m[1]); k = n.get(s, 0); n[s] = k + 1; out.add(s + (f"-{k}" if k else ""))
    return out
rel = dead = 0; urls = {}
for f in files:
    t = (ROOT / f).read_text(encoding="utf-8")
    nofence = re.sub(r"```.*?```", "", t, flags=re.S)
    for m in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)[^)]*\)", re.sub(r"`[^`]*`", "", nofence)):
        g = m[1]
        if g.startswith("http"): urls.setdefault(g, f); continue
        if g.startswith("mailto:"): continue
        rel += 1; p, _, a = g.partition("#")
        tgt = (ROOT / f).parent / p if p else ROOT / f
        ok = tgt.exists() and (not a or tgt.suffix != ".md" or a in heads(tgt))
        if not ok: dead += 1; print("DEAD", f, g)
    for u in re.findall(r"https?://[^\s)>`\"'|,]+", nofence): urls.setdefault(u.rstrip(".;:"), f)
print(f"RESULT relative_links={rel} links"); print(f"RESULT dead_relative={dead} links")
real = {u: f for u, f in urls.items() if not re.search(r"[<>{}*$]|example|OWNER|developer\.tibber\.com|/O/R", u)}
if "--offline" not in sys.argv:
    def head(u):
        c = "000"
        for flag in (["-I"], []):
            p = subprocess.run(["curl", "-sS", "-L", *flag, "-o", "/dev/null", "-m", "15", "-A", "link-check", "-w", "%{http_code}", u.split("#")[0]], capture_output=True, text=True)
            c = p.stdout[-3:]
            if c.startswith("2"): break
        return c
    with ThreadPoolExecutor(8) as ex: codes = dict(zip(real, ex.map(head, real)))
    for u, c in sorted(codes.items()): print(" ", c, u, "<-", real[u])
    print(f"RESULT external_urls={len(codes)} urls")
    print(f"RESULT dead_external={sum(c in ('404', '410') for c in codes.values())} urls")
    print(f"RESULT unread_external={sum(not c.startswith('2') and c not in ('404', '410') for c in codes.values())} urls")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))
