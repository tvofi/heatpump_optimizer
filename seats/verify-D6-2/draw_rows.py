#!/usr/bin/env python3
"""verify-D6-2 miss-rate draw: 30 rows with verdict true from each LEDGER.tsv, random.Random(13).sample over file order.
Run from the tree root: python3 $HOME/verify-D6-2/draw_rows.py"""
import csv, random, sys
csv.field_size_limit(10**9); H = ["unit", "line", "kind", "command", "result", "verdict", "truth"]
for s in ("s3", "s4", "s6"):
    rows = [dict(zip(H, l.rstrip("\n").split("\t"))) for l in open(f"dev/audit/rounds/round13/D6/{s}/LEDGER.tsv", encoding="utf-8")][1:]
    t = [r for r in rows if r["verdict"] == "true"]
    for i, r in enumerate(random.Random(13).sample(t, 30), 1):
        print(f"[{s}-{i}] {r['unit']} L{r['line']} | CMD {r['command'][:130]} | RES {r['result'][:420]} | TRUTH {r.get('truth','')[:160]}")
