#!/usr/bin/env python3
"""D6-s3: LEDGER.tsv, one row per text unit, each claim decided by an executed check.

Metric: rows by verdict; `anchor_missing` is the number of claim rows whose quoted deciding code is not in the named
baseline file (must be 0). A `false` row takes its result from the output of ui_claims.py or more_claims.py; any other claim row re-reads its
deciding line (rows/dNN.tsv: index, kind, status, site, code, note, located by helpers and judged by the seat).

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/build_ledger.py ui_claims.log more_claims.log (both with their path) [--control]
Expected (exact): anchor_missing=0. --control shuffles the quotes among the claim rows (seed 3) and writes no ledger.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B3, 4 cores, Linux.
"""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger as T  # noqa: E402
HERE = Path(__file__).parent
PKG = "custom_components/heatpump_optimizer/"
files = sorted({l.split("\t")[2].strip() for l in (HERE / "scopes.txt").read_text().splitlines() if l.count("\t") >= 2})
units = T.enumerate_units(".", files, "D6")
norm = lambda t: " ".join(t.split())
one = lambda t: norm(t).replace("\t", " ")
first = {}
origin = [first.setdefault(norm(u[3]), i) for i, u in enumerate(units)]
false = {}
for log, l in [(a, l) for a in sys.argv[1:] if a.endswith(".log") for l in Path(a).read_text().splitlines()]:
    m = re.match(r'FALSE (\S+) \[(.*?)\] "(.*?)" -- (.*)', l)
    if m: false.setdefault((m[1], m[3]), (f"{Path(log).stem}.py [{m[2]}]", m[4]))
rows, bad_rows = {}, []
for f in sorted((HERE / "rows").glob("d*.tsv")):
    for l in f.read_text().splitlines():
        r = l.split("\t")
        if len(r) == 6 and r[0].isdigit(): rows[int(r[0])] = r[1:]
        else: bad_rows.append((f.name, l[:80]))
if "--control" in sys.argv:
    import random
    keys = [i for i, r in sorted(rows.items()) if r[0] == "claim" and r[1] in ("match", "partial")]
    codes = [rows[i][3] for i in keys]; random.Random(3).shuffle(codes)
    for i, c in zip(keys, codes): rows[i][3] = c
JUDGED = json.loads((HERE / "judged.json").read_text())  # index -> [verdict, truth(, command, result)], the seat's own
src, by_name = {}, collections.defaultdict(list)
for root in (PKG, "tools", "tests", ".claude", ".agents", "dev"):
    for p in Path(root).rglob("*"):
        if p.is_file() and "rounds" not in p.parts: by_name[p.name].append(str(p))


def anchored(site, code):
    """(found, where): the quoted code, or each longest piece of it, stands in the named file near the named line."""
    m = re.match(r"([\w./-]+?\.\w+)(?::(\d+))?", site)
    if not m: return False, site
    cand = [m[1]] if Path(m[1]).is_file() else [PKG + m[1]] if Path(PKG + m[1]).is_file() else by_name.get(Path(m[1]).name, [])
    squash = lambda t: re.sub(r"\s+|['\"]", "", t)
    for c in cand:
        text = src.setdefault(c, Path(c).read_text(encoding="utf-8", errors="replace"))
        pieces = [squash(x) for x in re.split(r"\.\.\.|…|\s;\s|\s#\s|\s\|\s", code)]
        pieces = [x for x in pieces if len(x) >= 8] or [squash(code)]
        flat = src.setdefault(c + "#", squash(text))
        if max(pieces, key=len)[:60] in flat: return True, f"{c}:{m[2] or ''}"
        if m[2] and len(text.splitlines()) >= int(m[2]):
            line = squash("".join(text.splitlines()[max(0, int(m[2]) - 3):int(m[2]) + 4]))
            words = set(re.findall(r"[A-Za-z_]{5,}", code))
            near = set(re.findall(r"[A-Za-z_]{5,}", " ".join(text.splitlines()[max(0, int(m[2]) - 4):int(m[2]) + 6])))
            if words and len(words & near) >= max(1, len(words) * 0.6): return True, f"{c}:{m[2]}"
    return False, site


out, missing, count, used = ["\t".join(T.HEADER)], [], collections.Counter(), set()
for i, u in enumerate(units):
    uid, line, kind, text = u
    o = origin[i]; name = uid.split("#")[0].split("/")[-1]; t = norm(text)
    hit = next((k for k in false if k[0] == name and norm(k[1]) in t), None)
    if kind == "file" and t == uid.split("#")[0]:
        out.append(f"{uid}\t{line}\tno-claim\ttext_ledger.py units\tno user-visible prose in the file\t-\t"); count["no-claim"] += 1; continue
    if hit:
        used.add(hit); sym, got = false[hit]
        out.append("\t".join([uid, str(line), "claim", sym, one(got)[:400], "false", one(got)[:400]])); count["false"] += 1; continue
    r = rows.get(i) or rows.get(o)
    if r is None: bad_rows.append((uid, "no row")); continue
    k, status, site, code, note = r
    j = JUDGED.get(str(i)) or JUDGED.get(str(o))
    if k != "claim" and not j:
        out.append("\t".join([uid, str(line), "no-claim", "-", one(f"{k}: {note}"), "-", ""])); count["no-claim"] += 1; continue
    if j: verdict, truth = j[:2]
    elif status in ("match", "partial"): verdict, truth = "true", ""
    else: verdict, truth = "unverifiable", one(note) if len(note) > 2 else "nothing in the tree decides it"
    if j and len(j) == 4:
        out.append("\t".join([uid, str(line), "claim", one(j[2]), one(j[3]), verdict, truth])); count[verdict] += 1; continue
    ok, where = anchored(site, code)
    if verdict == "true" and not ok: missing.append((i, status, site, code[:90]))
    res = one(code if ok else "no deciding line in the tree") + (f"  [limits: {one(note)}]" if status == "partial" and verdict == "true" else "")
    out.append("\t".join([uid, str(line), "claim", f"read {where}", res or "-", verdict, truth])); count[verdict] += 1
"--control" in sys.argv or (HERE / "LEDGER.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
for m in missing[:0 if "--control" in sys.argv else None]: print("MISSING", *m, sep=" | ")
for b in bad_rows: print("BADROW", b)
for k in set(false) - used: print("UNMATCHED", k)
for k, n in sorted(count.items()): print(f"RESULT rows_{k.replace('-', '_')}={n} rows")
print(f"RESULT anchor_missing={len(missing)} rows\nRESULT units={len(units)} units")
sys.exit(1 if missing or bad_rows or set(false) - used else 0)
