#!/usr/bin/env python3
"""Links of this seat's Markdown files: internal targets and anchors resolve, external hosts answer.

Metric: internal links with no file or heading; external URLs by HTTP status.
Run: REPO=<full clone> python3 dev/audit/rounds/round13/D6/s1/links.py [--net] [--perturb]
--perturb drops every heading in memory; broken internal links must go up. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os, re, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
FILES = ["README.md", "ROADMAP.md", "DISCLAIMER.md", "RELEASE_NOTES.md", "docs/configuration.md"]
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
tree = set(subprocess.run(["git", "-C", os.environ.get("REPO", "."), "ls-tree", "-r", "--name-only", REF], capture_output=True, text=True).stdout.split("\n"))
dirs = {os.path.dirname(t) for t in tree} | {d for t in tree for d in [t.rsplit("/", i)[0] for i in range(1, t.count("/") + 1)]}


def anchors(path):
    text, seen, out = open(path).read(), {}, set(re.findall(r'<a id="([^"]+)"', open(path).read()))
    fence = False
    for l in text.splitlines():
        fence ^= l.startswith("```")
        if (m := re.match(r"#{1,6} (.+)", l)) and not fence and "--perturb" not in sys.argv:
            t = re.sub(r"[*`]|\[([^]]*)\]\([^)]*\)", r"\1", m[1]).strip().lower()
            s = "".join(c for c in t if c in " -_" or unicodedata.category(c)[0] in "LN").replace(" ", "-")
            k = seen.get(s, 0); seen[s] = k + 1
            out.add(s if not k else f"{s}-{k}")
    return out


ext, broken, internal = {}, [], 0
for f in FILES:
    for n, l in enumerate(open(f), 1):
        urls = re.findall(r"\]\(([^)\s]+)\)", l) + re.findall(r'(?:src|srcset|href)="([^"]+)"', l) + re.findall(r"^\[[^]]+\]: (\S+)", l)
        for u in urls:
            if u.startswith("http"):
                ext.setdefault(u.split("#")[0], []).append(f"{f}:{n}")
                continue
            internal += 1
            p, _, frag = u.partition("#")
            tgt = os.path.normpath(os.path.join(os.path.dirname(f), p)) if p else f
            if tgt not in tree and tgt.rstrip("/") not in dirs:
                broken.append((f, n, u, "no such file"))
            elif frag and tgt.endswith(".md") and os.path.exists(tgt) and frag not in anchors(tgt):
                broken.append((f, n, u, "no such heading"))
for b in broken:
    print("BROKEN", *b, sep="\t")


def head(u):
    r = subprocess.run(["curl", "-sS", "-L", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "20", u], capture_output=True, text=True)
    return u, r.stdout or "000", r.stderr.strip()[:90]


BLOCKED = ("img.shields.io", "developer.tibber.com", "my.home-assistant.io", "www.python.org", "hacs.xyz", "buymeacoffee.com")
if "--net" in sys.argv:
    todo = [u for u in ext if u.split("/")[2] not in BLOCKED]
    with ThreadPoolExecutor(4) as ex:
        for u, c, e in ex.map(head, todo):
            print("URL", c, u, ext[u][0], e, sep="\t", flush=True)
print(f"RESULT internal_links={internal} count\nRESULT internal_broken={len(broken)} count\nRESULT external_urls={len(ext)} count")
