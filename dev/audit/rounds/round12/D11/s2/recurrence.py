#!/usr/bin/env python3
"""D11.M3 recurrence: verdict classes and friction ids past the recurring-error rule with no root-cause record.

Metric: keys `policy_lint.mjs --stats` prints at or over its threshold (3 merged pulls), `merge` and the families apart, whose
name appears in no record: bugclasses.json `_rca` entries, dev/audit/rca/*.md, dev/governance/decisions/*.md. Key match: the
whole word, or for a policy file its file name; a file name matches only in `_rca` and dev/audit/rca/.
Hooks tools/policy/policy_lint.mjs:cmdStats (its output, --stats FILE).
Perturbation: --record KEY adds a record naming KEY in memory: the count falls by 1.
Run (export root): python3 dev/audit/rounds/round12/D11/s2/recurrence.py --stats FILE [--record KEY]
 FILE: node tools/policy/policy_lint.mjs --stats --since 92d38ecb640bd462f2e19c0814d0f0b7df1ee692 (origin/main at the baseline)
"""
import envtail  # thread pin and the contract's tail lines
import argparse, json, pathlib, re
p = argparse.ArgumentParser(); p.add_argument("--stats", required=True); p.add_argument("--record", default=""); a = p.parse_args()
R = json.dumps(json.loads(pathlib.Path("dev/audit/config/bugclasses.json").read_text())["_rca"]) + " " + " ".join(f.read_text() for f in sorted(pathlib.Path("dev/audit/rca").glob("*.md")))
R += " " + a.record; D = " ".join(f.read_text() for f in pathlib.Path("dev/governance/decisions").glob("*.md"))
rows = []
for l in pathlib.Path(a.stats).read_text().split("\n"):
    m = re.match(r"\s+(\d+) / (\d+)\s+(.+?)\s+<- at or over threshold", l)
    if m and m[3] != "merge" and "(family)" not in m[3]: rows.append((m[3], int(m[1]), int(m[2])))
none = []
for k, n, e in rows:
    w = k.replace(" (rework)", ""); isf = w.endswith(".md"); w = w.split("/")[-1]; h = R if isf else R + " " + D
    if not re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", h): none.append((k, n, e))
print("INFO at_threshold", rows); print("INFO no_record", none)
print(f"RESULT keys_at_threshold={len(rows)} keys\nRESULT keys_without_record={len(none)} keys\nRESULT pulls_on_unrecorded_keys_max={max([n for _, n, _ in none] or [0])} pulls")
