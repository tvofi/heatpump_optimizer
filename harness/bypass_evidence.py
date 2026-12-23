#!/usr/bin/env python3
"""Verifier D11-late, s2-01 attack: is a merge without a green `gate` explained or covered elsewhere in the record?
Offline over own_merges.py's cache. For each such pull: seconds to the nearest other merge (a train lands several at once),
and every line of its own comments or of #3394 (naming it) that speaks of the gate, a red, a bypass, a batch or a train.
Run: python3 bypass_evidence.py --cache DIR --record 3394.comments.json"""
import argparse, json, pathlib, re
p = argparse.ArgumentParser(); p.add_argument("--cache", required=True); p.add_argument("--record", required=True); a = p.parse_args()
C = pathlib.Path(a.cache); R = json.loads((C / "rows.json").read_text()); rec = [l for c in json.loads(pathlib.Path(a.record).read_text()) for l in (c["body"] or "").split("\n")]
W = re.compile(r"ruleset|bypass|allow-red|admin|batch|train|\bred\b|\bgate\b|merged over|quota|lifted|disabled", re.I)
bad = [r for r in R if not r["green"]]; k = 0
for r in bad:
    mine = [b for _, _, b in json.loads((C / f"{r['n']}.com.json").read_text())]
    L = [("rec", l) for l in rec if re.search(rf"(?:#|pull/){r['n']}\b", l) and W.search(l)] + [("pr", l) for b in mine for l in b.split("\n") if W.search(l)]
    runs = json.loads((C / f"{r['n']}.gate.json").read_text())
    near = min(abs(__import__("datetime").datetime.fromisoformat(r["t"].rstrip("Z")).timestamp() - __import__("datetime").datetime.fromisoformat(o["t"].rstrip("Z")).timestamp()) for o in R if o["n"] != r["n"])
    k += bool(L); print(f"## {r['n']} {r['t']} near={near:.0f}s {r['ref'][:40]} | {r['title'][:70]} | runs {[(c, (d or '')[5:16]) for c, d, _ in runs][-3:]}")
    for s, l in L[:4]: print("   ", s, l.strip()[:260])
print(f"RESULT no_green_gate={len(bad)} pulls\nRESULT with_any_gate_line={k} pulls")
