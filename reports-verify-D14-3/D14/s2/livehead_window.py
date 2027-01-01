#!/usr/bin/env python3
"""D14.M3 N-livehead-operator-cancel over the prepared GitHub inputs.
Metric: cancelled ci.yml pull_request attempts at their branch's live head whose canceller is a
login other than github-actions[bot] (livehead_cancels.py:in_class), and the minutes they had run.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/livehead_window.py [INPUTS.json]
Hooks: dev/audit/harnesses/livehead_cancels.py:classify, in_class, follow (re-run on the raw attempts).
Null controls: every canceller forced to the bot reads 0; every head superseded reads 0.
Perturbation: attribute one class attempt to github-actions[bot]: class falls by 1.
Window 2026-12-30T00:00:00Z..2026-12-31T19:15:35Z; baseline 9b111749abb5. Counts from API records.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections, json, sys
sys.path.insert(0, "dev/audit/harnesses")
import livehead_cancels as L
row = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/d14-gh-inputs.json")))["rows"]["N-livehead-operator-cancel"]
att = row["attempts"]; can = row["cancellers"]
canm = {c["key"]: (c.get("by") or c.get("canceller")) for c in can} if isinstance(can, list) and "key" in can[0] else {r["key"]: r["by"] for r in row["items"]}
rows = L.classify(att, canm); cls = [r for r in rows if L.in_class(r)]
print("sample canceller", json.dumps(can[0])[:300] if isinstance(can, list) else "")
f = L.follow(cls, att)
print("kinds", collections.Counter(r["pr_kind"] for r in cls), "heads", len({r["sha"] for r in cls}), "branches", len({r["branch"] for r in cls}))
starts = collections.Counter(r["cancel"][:16] for r in cls); print("cancel minutes (bursts)", starts.most_common(8))
nb = [dict(r, by="@" + L.BOT) for r in rows]; nh = [dict(r, live=False) for r in rows]
one = [dict(r, by="@" + L.BOT) if r["key"] == cls[0]["key"] else r for r in rows]
print(f"RESULT livehead_class={len(cls)} attempts of {len(att)}\nRESULT minutes_lost={sum(r['minutes'] for r in cls):.1f} min (attempt start to cancel)")
for k, v in f.items(): print(f"RESULT {k}={v} attempts")
print(f"RESULT null_bot={sum(map(L.in_class, nb))} count\nRESULT null_head={sum(map(L.in_class, nh))} count\nRESULT perturbed_class={sum(map(L.in_class, one))} count")
