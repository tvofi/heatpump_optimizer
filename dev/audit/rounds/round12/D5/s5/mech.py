#!/usr/bin/env python3
"""D5-s5 mechanical criteria over every comment unit of the 18 files in round-12 scope.

Metric: C5 = units holding a sentence of more than 40 words (text_ledger's own SENT splitter; words are whitespace-separated
tokens holding a letter or digit); C2 = path or `name()` tokens a unit cites that resolve to no tracked file or definition.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/mech.py [--limit N] [--split] [--list]
Expected: see REPORT.md. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, Linux x86_64 container.
Instrumented symbol: tools/audit/text_ledger.py:enumerate_units (py_units, scan_c_like).
Perturbation: --split replaces every semicolon, colon and dash clause break by a full stop before the units are read; C5 must fall.
"""
import re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FILES, ROOT, UNITS, text_ledger as tl

LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 40
t0p, t0t = time.process_time(), time.thread_time()


def plain(t):
    """Prose of a unit: markers dropped; a blank, list, table or usage line, or an indented block, ends the paragraph."""
    paras, cur, prev = [], [], None
    for l in t.splitlines():
        body = re.sub(r"^\s*#+:?", "", l)
        ind = len(body) - len(body.lstrip())
        table = re.search(r"\S {2,}\S", body) and not re.search(r"[.!?]  \S", body)
        if (not body.strip() or table or re.match(r"^\s*([-*+]\s|\d+[.)]\s|[\w./-]+\.(sh|py) |\(?[a-z0-9]{1,3}\)\s|[A-Z][\w -]{0,24}:\s|\[|PYTHONPATH)", body)
                or prev is not None and ind != prev):
            paras.append(cur); cur = []
        prev = ind if body.strip() else None
        if body.strip():
            cur.append(body.strip())
    return [" ".join(p) for p in paras + [cur] if p]


def longest(t):
    best = (0, "")
    for p in plain(t):
        if "--split" in sys.argv:
            p = re.sub(r"\s*(;|:| --)\s+(\w)", lambda m: ". " + m.group(2).upper(), p)
        for s in tl.SENT.split(p):
            n = sum(bool(re.search(r"\w", w)) for w in s.split())
            best = max(best, (n, s))
    return best


names = {p.relative_to(ROOT).as_posix() for r in ("tools", "tests", "dev", "docs", "custom_components", ".claude", ".github")
         for p in (ROOT / r).rglob("*") if p.is_file()}
bases = {n.rsplit("/", 1)[-1] for n in names}
code = "\n".join((ROOT / n).read_text(errors="replace") for n in names if n.endswith((".py", ".sh", ".mjs", ".js", ".yml")) and "/rounds/" not in n)
defs = set(re.findall(r"(?:def|class|function)\s+(\w+)", code)) | set(re.findall(r"^\s*(\w+)\s*\(\)\s*\{", code, re.M))
c5, c2 = [], []
for uid, line, kind, t in UNITS:
    n, s = longest(t)
    if n > LIMIT:
        c5.append((uid, line, n, s))
    for m in re.findall(r"(?<![\w/.<$-])((?:[\w.-]+/)*[\w.-]+\.(?:py|sh|mjs|js|json|md|yml|txt))(?![\w/])", t):
        if m not in names and m.rsplit("/", 1)[-1] not in bases:
            c2.append((uid, line, m))
    for m in re.findall(r"`?\b([a-z_]\w{3,})\(\)", t):
        if m not in defs and not re.search(r"\b%s\(" % m, code.replace(t, "")):
            c2.append((uid, line, m + "()"))
if "--list" in sys.argv:
    for r in c5:
        print("C5", *r[:3], r[3][:150], sep="\t")
    for r in c2:
        print("C2", *r, sep="\t")
print(f"RESULT units={len(UNITS)} units")
print(f"RESULT c5_long_sentence_units={len(c5)} units")
for f in FILES:
    k = sum(r[0].startswith(f + "#") for r in c5)
    if k:
        print(f"RESULT c5[{f}]={k} units")
print(f"RESULT c2_unresolved={len(c2)} citations")
print(f"RESULT thread_factor={(time.process_time() - t0p) / max(time.thread_time() - t0t, 1e-9):.2f}")
print(f"RESULT load1={open('/proc/loadavg').read().split()[0]}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
