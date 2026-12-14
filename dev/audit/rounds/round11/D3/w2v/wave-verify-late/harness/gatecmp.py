#!/usr/bin/env python3
"""GATE lens (verifier D3-w2v): per key and per box that gated it, compare the committed gate record
wave/D3-<box>/gates/<key>.json with that box's null (gates/null.json) and with the green null at
judge-retake/gates/null.json. Reports scripts failing under the mutant and not under the box null, and every
`N of M ... FAILED` count that is higher under the mutant than under the box null.
Command: python3 harness/gatecmp.py <tree> <out.json>"""
import json, re, sys, pathlib
tree = pathlib.Path(sys.argv[1]); D = tree / "dev/audit/rounds/round11/D3"
green = json.load(open(D / "judge-retake/gates/null.json"))
def counts(rec):
    return {s: v for s, v in (rec.get("fail_lines") or {}).items() if isinstance(v, int)}
def logcounts(p):
    if not p.exists(): return None
    return sorted(set(m.group(0) for m in re.finditer(r"\d+ of \d+ [A-Z ]*FAILED", p.read_text(errors="replace"))))
res = {}
for line in open(pathlib.Path(__file__).with_name("keys.tsv")):
    if not line.strip(): continue
    key = line.split("\t")[0]; res[key] = {}
    for box in ("D3-g46", "D3-g46-h", "D3-g47", "D3-g47-h"):
        g = D / f"s1/wave/{box}/gates/{key}.json"
        if not g.exists(): continue
        r = json.load(open(g)); n = json.load(open(D / f"s1/wave/{box}/gates/null.json"))
        rf, nf = set(r.get("failed_scripts") or []), set(n.get("failed_scripts") or [])
        rc, nc = counts(r), counts(n)
        higher = {s: [rc[s], nc.get(s)] for s in rc if rc[s] > nc.get(s, 0)}
        ml, nl = logcounts(g.with_suffix(".log")), logcounts(D / f"s1/wave/{box}/gates/null.log")
        res[key][box] = {"verdict": r.get("verdict"), "gate_rc": r.get("gate_rc"), "failed": sorted(rf),
                         "box_null_failed": sorted(nf), "extra_vs_box_null": sorted(rf - nf), "missing_vs_box_null": sorted(nf - rf),
                         "higher_counts_vs_box_null": higher, "mutant_counts": rc, "box_null_counts": nc,
                         "extra_vs_green_null": sorted(rf - set(green.get("failed_scripts") or [])),
                         "summary": r.get("summary"), "log_count_lines": ml, "null_log_count_lines": nl,
                         "log_count_lines_differ": (ml != nl) if ml is not None and nl is not None else None, "wall_s": r.get("wall_s"), "load1": [r.get("load1_start"), r.get("load1_end")]}
json.dump(res, open(sys.argv[2], "w"), indent=1)
for k, v in res.items():
    for b, x in v.items(): print(k, b, x["verdict"], "failed", x["failed"], "extra_vs_box_null", x["extra_vs_box_null"], "higher", x["higher_counts_vs_box_null"], "logdiff", x["log_count_lines_differ"], x["log_count_lines"])
