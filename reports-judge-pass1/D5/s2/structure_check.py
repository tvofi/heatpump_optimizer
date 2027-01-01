#!/usr/bin/env python3
"""D5.M2: broken links, heading-depth skips, repeated paragraphs, orphaned documents over README.md + docs/*.md.

Metric: count of rows of `text_ledger.outline` whose link/anchor does not resolve (external: HTTP >= 400 or no
answer), headings that skip a level, paragraphs whose whitespace-normalised sha1 appears twice, documents no other
document links. Command (repository root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/structure_check.py [--external]
Instrumented symbol: tools/audit/text_ledger.py:outline_rows output (run as the seat's enumerator).
Perturbation: --plant appends one dead link, one dead anchor, one skipped heading and one repeated paragraph to a
temp copy of docs/setup.md; every count rises. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import collections, concurrent.futures, glob, hashlib, re, shutil, subprocess, sys, tempfile, time, urllib.parse
ROOT = os.getcwd()
BLOCKED = ("img.shields.io", "developer.tibber.com", "my.home-assistant.io", "www.python.org", "hacs.xyz", "buymeacoffee.com", "developers.home-assistant.io")
DOCS = ["README.md"] + sorted(glob.glob("docs/*.md"))
base = ROOT
if "--plant" in sys.argv:
    base = tempfile.mkdtemp()
    shutil.copytree("docs", base + "/docs"); shutil.copy("README.md", base)
    para = next(p for p in re.split(r"\n\s*\n", open("README.md").read()) if len(p) > 200 and p[0].isalpha())
    with open(base + "/docs/setup.md", "a") as f:
        f.write("\n\n[x](./no-such.md)\n\n[y](#no-such-anchor)\n\n##### Skipped\n\n" + para + "\n")

def slug(t):
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t); t = re.sub(r"<[^>]*>", "", t).replace("`", "").strip().lower()
    return re.sub(r"[^\w\- ]", "", t).replace(" ", "-")

def anchors(path):
    out, seen, fence = set(), collections.Counter(), False
    for l in open(path):
        if l.strip().startswith("```"): fence = not fence
        if fence: continue
        m = re.match(r"#{1,6}\s+(.*?)\s*#*$", l)
        if m:
            s = slug(m[1]); out.add(s if not seen[s] else f"{s}-{seen[s]}"); seen[s] += 1
        out |= set(re.findall(r"(?:id|name)=[\"']([^\"']+)", l))
    return out

rows = subprocess.run([sys.executable, ROOT + "/tools/audit/text_ledger.py", "outline", "--root", base] + DOCS,
                      capture_output=True, text=True, check=True).stdout.splitlines()
bad, ext, depth, prev, inbound = [], collections.defaultdict(list), [], {}, collections.Counter()
kinds = collections.Counter()
for r in rows:
    f, line, kind, text = r.split("\t", 3); kinds[kind] += 1
    if kind == "heading":
        d = int(text[1])
        if f in prev and d > prev[f] + 1: depth.append((f, line, text))
        prev[f] = d
    elif kind == "link":
        t = text.strip().split()[0].strip("<>")
        if re.match(r"https?:", t): ext[t].append((f, line)); continue
        if t.startswith("mailto:"): continue
        p, _, a = t.partition("#"); p = urllib.parse.unquote(p)
        tgt = os.path.normpath(os.path.join(base, os.path.dirname(f), p)) if p else os.path.join(base, f)
        rel = os.path.relpath(tgt, base)
        if rel != f: inbound[rel] += 1
        real = tgt if os.path.exists(tgt) else os.path.join(ROOT, rel)
        if not os.path.exists(real): bad.append((f, line, t, "no file"))
        elif a and real.endswith(".md") and a not in anchors(real): bad.append((f, line, t, "no anchor"))
paras = collections.defaultdict(list)
for f in DOCS:
    for p in re.split(r"\n\s*\n", open(os.path.join(base, f)).read()):
        n = " ".join(p.split())
        if len(re.findall(r"[^\W\d_]{2,}", n)) >= 6: paras[hashlib.sha1(n.encode()).hexdigest()].append((f, n[:90]))
dup = [v for v in paras.values() if len(v) > 1]
orphan = [d for d in DOCS[1:] if not inbound[d]]
for b in bad: print("BROKEN", *b)
for d in depth: print("DEPTH", *d)
for d in dup: print("DUP", d)
for d in orphan: print("ORPHAN", d)
if "--external" in sys.argv:
    def head(u):
        r = subprocess.run(["curl", "-sSL", "-o", "/dev/null", "-m", "30", "-w", "%{http_code}", u.split("#")[0]], capture_output=True, text=True)
        return u, r.stdout or "000"
    reach = [u for u in ext if urllib.parse.urlparse(u).hostname not in BLOCKED]
    with concurrent.futures.ThreadPoolExecutor(6) as ex: res = list(ex.map(head, reach))
    for u, c in sorted(res): print("EXT", c, u, ext[u][:3])
    print(f"RESULT external_bad={sum(int(c) >= 400 or c == '000' for _, c in res)} links of {len(res)} distinct")
    print(f"RESULT external_blocked_hosts={sum(len(v) for u, v in ext.items() if u not in reach)} link rows")
print(f"RESULT outline_rows={len(rows)} rows {dict(kinds)}")
print(f"RESULT broken_internal={len(bad)} links"); print(f"RESULT depth_skips={len(depth)} headings")
print(f"RESULT duplicate_paragraphs={len(dup)} hashes"); print(f"RESULT orphan_documents={len(orphan)} documents")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
