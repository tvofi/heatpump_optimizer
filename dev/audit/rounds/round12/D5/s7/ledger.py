#!/usr/bin/env python3
"""Join the seat's harness outputs into the D5.M4 ledger text_ledger.py check reads, one row per unit.

Metric: ledger rows by verdict; `unverifiable` is a unit no committed harness executed a C1 check of.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/ledger.py <claims.py --out TSV>
        then python3 tools/audit/text_ledger.py check --dim D5 dev/audit/rounds/round12/D5/s7/ledger.tsv --plant tests/features.py
Writes ledger.tsv and not_reached.json beside itself. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce.
"""
import collections, json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, "tools/audit"); sys.path.insert(0, "tests")
import case_select, text_ledger  # noqa: E402
HERE = Path(__file__).resolve().parent; F = "tests/features.py"; D = "dev/audit/rounds/round12/D5/s7/"
src = Path(F).read_text(); units = text_ledger.units_of(F, src, "D5")
row = {}
for l in (HERE / "constants.tsv").read_text().splitlines():
    if not l.startswith("##"):
        u, held, ex = l.split("\t"); row[u] = (D + "constants.py", f"{ex} -> True", "true", "")
for l in Path(sys.argv[1]).read_text().splitlines():
    u, line, at, ok, val, *near = l.split("\t")
    if ok == "None" or row.get(u, ("",) * 3)[2] == "false": continue
    row[u] = (D + "claims.py", f"line {at}: {val[:160]}; adjacent check {near[0]} {near[1]}", "true" if ok == "True" else "false", "" if ok == "True" else f"production delivers {val[:120]}")
out = subprocess.run([sys.executable, D + "stale.py"], capture_output=True, text=True).stdout
for l in out.splitlines():
    m = re.match(r"STALE (.+?): (tests/\S+) line \d+; (.+)", l)
    if m: row[m[2]] = (D + "stale.py", m[1] + ": " + m[3], "false", m[3].split("; ")[-1])
lines, n = ["\t".join(("unit", "line", "kind", "command", "result", "verdict", "truth"))], collections.Counter()
left = []
for u, ln, kind, t in units:
    bare = re.sub(r"[-=#\s]|noqa(:\s*[A-Z]+\d+(,\s*[A-Z]+\d+)*)?|type:\s*ignore(\[[\w-]+\])?|pragma:.*", "", t)
    if u in row: r = ("claim", *row[u])
    elif not bare: r = ("no-claim", "", "", "-", "")
    else:
        r = ("claim", D + "battery.py", "paths, symbols, cited constants and length checked; statement not executed", "unverifiable", "no executed check of the statement")
        left.append(ln)
    n[r[3] if r[0] == "claim" else "no-claim"] += 1
    lines.append("\t".join([u, str(ln), *(" ".join(str(x).split()) for x in r)]))
(HERE / "ledger.tsv").write_text("\n".join(lines) + "\n")
spans = case_select.split(src)[2]
lo = [1] + [s.stmts[0].lineno for s in spans if s.stmts][1:]
grp = collections.Counter(max((i for i, a in enumerate(lo) if a <= ln), default=0) for ln in left)
ks = sorted(grp); step = -(-len(ks) // 150)
names = []
for i in range(0, len(ks), step):
    part = ks[i:i + step]; hi = lo[part[-1] + 1] - 1 if part[-1] + 1 < len(lo) else len(src.splitlines())
    names.append(f"tests/features.py:{lo[part[0]]}-{hi} ({sum(grp[k] for k in part)} units)")
(HERE / "not_reached.json").write_text(json.dumps(names, indent=1) + "\n")
print(f"RESULT units={len(units)} count\nRESULT examined={len(units) - len(left)} count\nRESULT not_reached={len(left)} count")
for k, v in sorted(n.items()): print(f"RESULT rows_{k}={v} count")
