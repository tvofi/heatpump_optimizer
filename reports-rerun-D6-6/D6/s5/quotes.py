#!/usr/bin/env python3
"""metric: units of dev/programme/RULINGS.md whose quoted words (or, for an entry with none, its named ids) stand in a
second record: another tracked file outside dev/audit/rounds, or a commit message of main
command: HPO_GIT=<clone with history> python3 dev/audit/rounds/round13/D6/s5/quotes.py > dev/audit/rounds/round13/D6/s5/QUOTES.txt
expected: RESULT second_record as committed in QUOTES.txt, exact; text is compared with whitespace, quotes and case folded
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, linux x86_64"""
import os, re, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]; sys.path.insert(0, str(ROOT / "tools/audit"))
import text_ledger as t
SRC = "dev/programme/RULINGS.md"; SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
fold = lambda s: re.sub(r"[\s\"'“”‘’`*#>|\\]+", " ", s).lower().strip()
files = []
for p in ROOT.rglob("*"):
    r = p.relative_to(ROOT).as_posix()
    if p.is_file() and p.suffix in (".md", ".json", ".py", ".mjs", ".js", ".sh", ".yml", ".tsv", ".txt", ".mdc") and r != SRC and not r.startswith("dev/audit/rounds/") and p.stat().st_size < 6e6:
        files.append((r, fold(p.read_text(encoding="utf-8", errors="ignore").replace("\\n", " "))))
git = os.environ.get("HPO_GIT")
log = subprocess.run(["git", "-C", git, "log", "--format=%x00%h %B", SHA], capture_output=True, text=True).stdout.split("\0")[1:] if git else []
msgs = [(m.split(" ", 1)[0], fold(m)) for m in log]
n = hit = 0
for uid, line, kind, s in t.units_of(SRC, t.read(ROOT, SRC), "D6"):
    s = " ".join(s.split())
    frag = [q for q in re.findall(r"[\"“]([^\"”]{18,})[\"”]?", s)]
    if not frag:
        body = re.sub(r"^[-*]\s*(\*\*)?|^\d{4}-\d\d-\d\d[^:]{0,40}:\s*", "", s)
        frag = [body] if len(body) >= 18 else []
    n += 1; found = None
    for q in frag:
        k = fold(q).strip(" .;:,()")[:90]
        if len(k) < 16: continue
        found = next((f for f, x in files if k in x), None) or next((f"commit {h}" for h, x in msgs if k in x), None)
        if found: print(f"{uid} line {line}: SECOND RECORD {found}: {k}"); hit += 1; break
    if not found: print(f"{uid} line {line}: none in {len(files)} files and {len(msgs)} commit messages")
print(f"RESULT units={n} units"); print(f"RESULT second_record={hit} units"); print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))
